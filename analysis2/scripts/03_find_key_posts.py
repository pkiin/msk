"""Step 3 — 질적 검토용 핵심 게시물 후보 발굴 + 데이터 품질 점검.

사용법:
    python 03_find_key_posts.py <combined.json> [--mode MODE]

MODE (기본: all):
  incidents   사고 서사 후보를 engagement(score + 2*댓글수) 순으로 나열
  experts     전문가 리뷰·감사·펜테스트류 게시물
  questions   "what must I know" 류 질문 게시물 (논문 동기의 직접 증거)
  top         월별 상위 게시물 (이벤트/밈 편향 육안 확인용)
  quality     재게시(제목 완전일치)·다작 작성자(홍보 계정 의심)·게시물 유형 분포
  all         위 전부

여기서 뽑힌 후보는 사람이 직접 읽거나(04_read_posts.py),
LLM 라벨링 파이프라인(prompts/labeling_prompt.md)에 넣는다.
"""
import json, sys, re, datetime, collections

INCIDENT_RX = re.compile(
    r'(deleted (my|the|all)|wiped|lost (all|my|everything)|got hacked|hacked my'
    r'|charged me|bill(ed)? me|\$\d{3,}|nightmare|disaster|ruined'
    r'|broke (my|everything|the whole)|data ?base (is )?gone|leak(ed)?|exposed'
    r'|i.?m stuck|completely stuck|gave up|had to hire|scam)', re.I)

EXPERT_RX = re.compile(
    r'(reviewed .{0,30}(apps|sites|projects)|security (audit|review)|pentest'
    r'|penetration test|i audit|i hacked|dev shop|senior (engineer|dev)'
    r'|\d+ years? (of|as|in).{0,20}(dev|engineer|coding))', re.I)

QUESTION_RX = re.compile(
    r'(what (do|should) i (need to )?(know|learn)|do i need to (know|learn|understand)'
    r'|should i learn (to code|coding|programming)|how much (coding|code) do i need'
    r'|without knowing (how to )?cod)', re.I)


def month(p):
    return datetime.datetime.utcfromtimestamp(p['created_utc']).strftime('%Y-%m')


def text(p):
    return ((p.get('title') or '') + ' ' + (p.get('selftext') or '')).lower()


def engagement(p):
    return (p.get('score') or 0) + 2 * (p.get('num_comments') or 0)


def listing(ps, n=40):
    for p in ps[:n]:
        print(f"{month(p)} {p['score']:5d} c{p['num_comments']:4d} | {p['title'][:95]}")
        pl = str(p.get('permalink') or '')
        print(f"        {pl if pl.startswith('http') else 'https://reddit.com' + pl}")


def main(in_path, mode='all'):
    with open(in_path) as f:
        posts = json.load(f)

    if mode in ('incidents', 'all'):
        c = [p for p in posts if INCIDENT_RX.search(text(p)) and len(p.get('selftext') or '') > 300]
        c.sort(key=lambda p: -engagement(p))
        print(f"\n### incident candidates ({len(c)})"); listing(c)

    if mode in ('experts', 'all'):
        c = [p for p in posts if EXPERT_RX.search(text(p)) and len(p.get('selftext') or '') > 300]
        c.sort(key=lambda p: -(p.get('score') or 0))
        print(f"\n### expert-review candidates ({len(c)})"); listing(c, 25)

    if mode in ('questions', 'all'):
        c = [p for p in posts if QUESTION_RX.search(text(p))]
        c.sort(key=lambda p: -(p.get('num_comments') or 0))
        print(f"\n### 'what must I know' questions ({len(c)})"); listing(c, 15)

    if mode in ('top', 'all'):
        print("\n### top posts per month (event/meme skew check)")
        for m in sorted(set(month(p) for p in posts)):
            mp = sorted([p for p in posts if month(p) == m], key=lambda p: -(p.get('score') or 0))[:5]
            print(f"--- {m}")
            for p in mp:
                print(f"  {p['score']:5d} | {p['title'][:90]}")

    if mode in ('quality', 'all'):
        print("\n### data quality")
        tit = collections.Counter((p['title'] or '').strip().lower() for p in posts)
        print("exact-title reposts (extra copies):", sum(v - 1 for v in tit.values() if v > 1))
        au = collections.Counter(p['author'] for p in posts if p.get('author') not in (None, '[deleted]'))
        print("top authors (spam suspects):", au.most_common(10))
        types = collections.Counter()
        for p in posts:
            t, st = text(p), p.get('selftext') or ''
            if re.search(r'(i (built|made|created|launched|shipped)|check out my|just launched|my (new )?app)', t):
                types['showcase/self-promo'] += 1
            elif re.search(r'(\?|how do i|help|advice|should i|anyone else|recommend)', t) and len(st) > 100:
                types['question/help-seeking'] += 1
            elif len(st) < 50:
                types['meme/link/short'] += 1
            else:
                types['discussion/other'] += 1
        print("rough post types:", dict(types))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    mode = 'all'
    if '--mode' in sys.argv:
        mode = sys.argv[sys.argv.index('--mode') + 1]
    main(sys.argv[1], mode)
