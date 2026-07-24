"""Step 2 — 주제(테마)별 월간 추세 + 사고 서사 후보 추출.

사용법:
    python 02_theme_trends.py <combined.json> [incident_out.json]

분석 내용 (실제 세션에서 사용한 정규식 그대로):
  1. 실패 관련 11개 테마의 월별 게시물 비율 → "실패 유형 분포의 시간 안정성" 확인
  2. 1인칭 사고 서사(incident narrative) 패턴 매칭 → 질적 검토·LLM 라벨링 후보 추출
  3. 자기식별 비개발자 비율의 시계열

주의: 정규식 매칭은 발견용(recall 지향)이지 분류가 아님.
매칭된 글에는 밈·홍보가 섞여 있으므로 반드시 후속 질적 검토 또는
LLM 라벨링(prompts/labeling_prompt.md 참고)을 거쳐야 함.
"""
import json, sys, re, datetime, collections

# ── 테마 사전: 초안 논문의 실패 분류체계(프로토타입-프로덕션 격차, 디버깅 불능,
#    보안, 배포·비용, 유지보수 부채 등)를 정규식으로 조작화한 것 ──
THEMES = {
    'security_secrets':      r'\b(api key|apikey|secret|\.env\b|env var|leak|exposed|hardcod)',
    'auth_authz':            r'\b(auth(entication|orization)?\b|login|jwt|oauth|rls|row.level|permission|access control)',
    'debugging_stuck':       r'\b(stuck|debug|debugging|broken|breaks|infinite loop|loop of|can.?t fix|error after error|going in circles)',
    'db_dataloss':           r'\b(database|migration|supabase|postgres|schema|dropped|deleted (my|the|all)|data loss|wiped)',
    'deploy_hosting':        r'\b(deploy|deployment|vercel|netlify|hosting|production|prod\b|go live|launch(ed|ing)?\b)',
    'cost_billing':          r'\b(bill|billing|cost me|costs|token cost|credits|pricing|expensive|\$\d{2,})',
    'maintenance_spaghetti': r'\b(spaghetti|unmaintainable|tech(nical)? debt|refactor|rewrite|mess\b|codebase (is|became)|context window|forgets)',
    'security_hacked':       r'\b(hack(ed|er)?\b|vulnerab|breach|ddos|attack|injection|pwned)',
    'rollback_git':          r'\b(git\b|version control|rollback|roll back|revert|commit|branch)',
    'scaling':               r'\b(scal(e|ing|ability)|load|concurrent users|performance)',
    'no_code_experience':    r'\b(no (coding|code) (experience|background)|non.?(technical|dev|programmer|coder)|never coded|zero coding|don.?t know how to code|can.?t code)',
}

# 1인칭 사고 서사 탐지 (제목+본문, 대소문자 무시)
INCIDENT_RX = re.compile(
    r'(deleted (my|the|all)|wiped|lost (all|my|everything)|got hacked|hacked my'
    r'|charged me|bill(ed)? me|\$\d{3,}|nightmare|disaster|ruined'
    r'|broke (my|everything|the whole)|data ?base (is )?gone|leak(ed)?|exposed'
    r'|i.?m stuck|completely stuck|gave up|had to hire|scam)', re.I)

MIN_SELFTEXT_FOR_INCIDENT = 300  # 본문이 이보다 짧으면 밈/단문일 가능성이 높아 제외


def month(p):
    return datetime.datetime.utcfromtimestamp(p['created_utc']).strftime('%Y-%m')


def text(p):
    return ((p.get('title') or '') + ' ' + (p.get('selftext') or '')).lower()


def main(in_path, incident_out=None):
    with open(in_path) as f:
        posts = json.load(f)
    rx = {k: re.compile(v) for k, v in THEMES.items()}

    months = sorted(set(month(p) for p in posts))
    counts = {m: collections.Counter() for m in months}
    totals = collections.Counter()
    inc_by_month = collections.Counter()
    incidents = []

    for p in posts:
        m, t = month(p), text(p)
        totals[m] += 1
        for th, r in rx.items():
            if r.search(t):
                counts[m][th] += 1
        if INCIDENT_RX.search(t) and len(p.get('selftext') or '') > MIN_SELFTEXT_FOR_INCIDENT:
            inc_by_month[m] += 1
            incidents.append(p)

    # 표 출력: 월 × 테마 비율
    print(f"{'month':8s} {'posts':>6s} " + ' '.join(f"{k[:10]:>11s}" for k in THEMES) + f" {'incid.':>7s}")
    for m in months:
        row = ' '.join(f"{100*counts[m][k]/totals[m]:10.1f}%" for k in THEMES)
        print(f"{m:8s} {totals[m]:6d} {row} {inc_by_month[m]:7d}")
    print(f"\nincident-like posts total: {len(incidents)}")

    if incident_out:
        with open(incident_out, 'w') as f:
            json.dump(incidents, f)
        print(f"saved incident candidates → {incident_out}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
