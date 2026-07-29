"""Step 7 — Stage 3: EXPERT_ADVICE 결함 목록 추출 (LLM 라벨링).

prompts/labeling_prompt.md의 Stage 3 프롬프트를 그대로 조작화.
Stage 1에서 type==EXPERT_ADVICE로 분류된 글에서, 저자가 관찰했다고 보고한
결함 클래스를 통제 어휘로 추출하고 주장 빈도·저자 자격을 함께 뽑는다.
→ "동일 결함이 여러 전문가 글에서 반복" (벤치마크 ground truth 외적 타당성)을 정량화.

사용법:
    python 07_stage3_experts.py --combined combined.json --stage1 stage1_labels.jsonl \
        --out stage3_experts.jsonl [--model ...] [--limit N] [--workers 6]
"""
import json, sys, argparse, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llm_common as L

DEFECT_CLASSES = [
    "exposed_secrets", "missing_authorization", "missing_server_validation",
    "no_rate_limiting", "no_error_handling", "cost_runaway", "destructive_command",
    "data_loss_no_backup", "env_mismatch_dev_prod", "architecture_decay",
    "dependency_supply_chain", "legal_compliance", "other",
]

SYSTEM = "You extract defect classes from expert reports about AI-built apps. Answer only in valid JSON."

TEMPLATE = """This post claims professional experience reviewing or fixing AI-built apps.
Extract every distinct defect class the author reports observing, mapped to:
{cats}

For each defect also extract:
- defect: one of the allowed values above
- claimed_frequency: e.g. "all apps reviewed", "9 out of 10", "common", unknown
- author_credential_claim: e.g. "pentester", "10+ yrs engineering manager"
- evidence_quote: one short verbatim phrase from the post supporting this defect

Post title: {title}
Post body: {selftext}
Top comments: {comments}

Answer in JSON as {{"defects": [ ... ]}} — a list of objects. Use only allowed defect values."""


def build_messages(p):
    user = TEMPLATE.format(
        cats="[" + ", ".join(DEFECT_CLASSES) + "]",
        title=(p.get('title') or '')[:500],
        selftext=(p.get('selftext') or '')[:6000],
        comments=L.top_comments(p, n=5, chars=400) or "(none captured)")
    return SYSTEM, user


def norm_defects(raw):
    lst = raw.get("defects") if isinstance(raw, dict) else raw
    if not isinstance(lst, list):
        return []
    out = []
    for d in lst:
        if isinstance(d, str):
            d = {"defect": d}
        if not isinstance(d, dict):
            continue
        name = str(d.get("defect", "")).strip().lower()
        if name not in DEFECT_CLASSES:
            name = "other"
        out.append({
            "defect": name,
            "claimed_frequency": d.get("claimed_frequency", "unknown"),
            "author_credential_claim": d.get("author_credential_claim", "unknown"),
            "evidence_quote": d.get("evidence_quote"),
        })
    return out


def parse_record(p, raw):
    return {
        "id": p["id"],
        "title": p.get("title"),
        "permalink": p.get("permalink"),
        "created_utc": p.get("created_utc"),
        "score": p.get("score"),
        "defects": norm_defects(raw) if "_error" not in raw else [],
        "error": raw.get("_error"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--combined', required=True)
    ap.add_argument('--stage1', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--model', default=None)
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--temperature', type=float, default=None)
    a = ap.parse_args()

    s1 = [json.loads(l) for l in open(a.stage1) if l.strip()]
    expert_ids = {r["id"] for r in s1 if r.get("type") == "EXPERT_ADVICE"}
    by_id = {p["id"]: p for p in json.load(open(a.combined))}
    pool = [by_id[i] for i in expert_ids if i in by_id]
    print(f"stage1 EXPERT_ADVICE: {len(expert_ids)} → codeable posts: {len(pool)}")

    key, model = L.get_config(a.model)
    cache = L.Cache(a.out)
    L.run_labeling(pool, cache, build_messages, parse_record, key, model,
                   temperature=a.temperature, workers=a.workers, limit=a.limit)

    # 결함별 언급 '글 수' (한 글 내 중복 제거)
    posts_with = collections.Counter()
    for r in cache.values():
        for d in {x["defect"] for x in r.get("defects") or []}:
            posts_with[d] += 1
    print("\nexpert posts mentioning each defect:", dict(posts_with.most_common()))


if __name__ == '__main__':
    main()
