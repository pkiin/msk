"""Step 5 — Stage 1: 게시물 유형 필터 (LLM 라벨링).

prompts/labeling_prompt.md의 Stage 1 프롬프트를 그대로 조작화한 것.
정규식으로 뽑은 후보(incident + expert)를 대상으로 유형을 분류하고
홍보/밈/스팸을 걸러 Stage 2/3의 입력을 확정한다.

입력: 02_theme_trends.py가 저장한 incidents.json + (선택) combined.json에서
      03의 EXPERT_RX로 뽑은 전문가 후보. 제목 완전일치 재게시는 dedupe.

사용법:
    python 05_stage1_filter.py --combined combined.json --incidents incidents.json \
        --out stage1_labels.jsonl [--model openai/gpt-5.4-mini] [--limit N] [--workers 6]

출력: stage1_labels.jsonl  (id, type, is_self_promo, author_claims_nontechnical, ...)
"""
import json, sys, argparse, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llm_common as L

# 03_find_key_posts.py와 동일한 전문가 후보 정규식 (재현성 유지)
EXPERT_RX = re.compile(
    r'(reviewed .{0,30}(apps|sites|projects)|security (audit|review)|pentest'
    r'|penetration test|i audit|i hacked|dev shop|senior (engineer|dev)'
    r'|\d+ years? (of|as|in).{0,20}(dev|engineer|coding))', re.I)

SYSTEM = "You label Reddit posts for a research corpus. Answer only in valid JSON."

TEMPLATE = """You are labeling a Reddit post from r/vibecoding for a research corpus.

Classify the post into exactly one of:
- INCIDENT: first-person account of a concrete failure, loss, or near-miss the author experienced while building software with AI coding tools
- EXPERT_ADVICE: advice, review findings, or checklist written from claimed professional experience (e.g., "as a senior engineer", pentest results)
- QUESTION: the author is asking for help, guidance, or what to learn
- SHOWCASE: promoting or demonstrating the author's own product/app
- META: memes, jokes, industry talk, model comparisons, motivation posts
- SPAM: advertising, repost farming, or engagement bait

Also output:
- is_self_promo: true/false (does the post primarily drive traffic to a product/service owned by the author?)
- author_claims_nontechnical: true/false/unclear (explicit statements only, e.g. "I can't code", "no coding background")

Post title: {title}
Post body: {selftext}

Answer in JSON: {{"type": ..., "is_self_promo": ..., "author_claims_nontechnical": ...}}"""


def text(p):
    return ((p.get('title') or '') + ' ' + (p.get('selftext') or '')).lower()


def build_messages(p):
    user = TEMPLATE.format(title=(p.get('title') or '')[:500],
                           selftext=(p.get('selftext') or '')[:4000])
    return SYSTEM, user


def parse_record(p, raw):
    return {
        "id": p["id"],
        "title": p.get("title"),
        "permalink": p.get("permalink"),
        "created_utc": p.get("created_utc"),
        "score": p.get("score"),
        "num_comments": p.get("num_comments"),
        "type": raw.get("type"),
        "is_self_promo": raw.get("is_self_promo"),
        "author_claims_nontechnical": raw.get("author_claims_nontechnical"),
        "error": raw.get("_error"),
    }


def dedupe_by_title(posts):
    """제목 완전일치 재게시 제거 — engagement 높은 1건만 유지 (라벨링 함정 #3)."""
    best = {}
    for p in posts:
        k = (p.get('title') or '').strip().lower()
        e = (p.get('score') or 0) + 2 * (p.get('num_comments') or 0)
        if k not in best or e > best[k][0]:
            best[k] = (e, p)
    return [v[1] for v in best.values()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--combined', required=True, help='01의 통합 corpus')
    ap.add_argument('--incidents', required=True, help='02의 incident 후보')
    ap.add_argument('--out', required=True, help='stage1 라벨 jsonl (캐시 겸용)')
    ap.add_argument('--model', default=None)
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--temperature', type=float, default=None)
    a = ap.parse_args()

    incidents = json.load(open(a.incidents))
    combined = json.load(open(a.combined))
    experts = [p for p in combined
               if EXPERT_RX.search(text(p)) and len(p.get('selftext') or '') > 300]

    # 후보 합집합 (id 기준) → dedupe(제목) → Stage 1 입력
    merged = {p["id"]: p for p in incidents}
    for p in experts:
        merged.setdefault(p["id"], p)
    pool = dedupe_by_title(list(merged.values()))
    # engagement(score + 2*댓글수) 상위부터 라벨 → --limit로 파일럿 시 고신호 우선
    pool.sort(key=lambda p: -((p.get('score') or 0) + 2 * (p.get('num_comments') or 0)))
    print(f"incident={len(incidents)} expert={len(experts)} "
          f"union={len(merged)} after title-dedupe={len(pool)}")

    key, model = L.get_config(a.model)
    cache = L.Cache(a.out)
    L.run_labeling(pool, cache, build_messages, parse_record, key, model,
                   temperature=a.temperature, workers=a.workers, limit=a.limit)

    # 유형 분포 요약
    import collections
    c = collections.Counter(r.get("type") for r in cache.values())
    print("\ntype distribution:", dict(c))
    print("self_promo=true:", sum(1 for r in cache.values() if r.get("is_self_promo") is True))


if __name__ == '__main__':
    main()
