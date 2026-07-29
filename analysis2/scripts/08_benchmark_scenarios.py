"""Step 8 — 12개 벤치마크 시나리오 후보 집계·생성.

Stage 2(INCIDENT 상세) + Stage 3(전문가 결함)의 LLM 라벨을 종합해,
초안 문서 §5의 12개 벤치마크 시나리오를 데이터로 재구성한다.
각 시나리오에 대해: 사고 사례 수, 전문가 글 언급 수, 심각도/지식깊이 분포,
근거 permalink(engagement 상위), 대표 인용구를 붙인다.

시나리오 11(무요청 변경+지연 발견), 12(dev/prod 미분리+백업 부재)는
단일 카테고리가 아니라 복합 신호로 산출:
  11 = agent_autonomous_action != none  AND  delay_to_discovery in {weeks, months}
  12 = failure_category ⊇ {env_mismatch_dev_prod} 또는 {data_loss_no_backup}

사용법:
    python 08_benchmark_scenarios.py --stage2 stage2_incidents.jsonl \
        --stage3 stage3_experts.jsonl --out-json scenarios.json --out-md scenarios.md
"""
import json, sys, argparse, datetime, collections

# 12개 시나리오 정의: (제목, 주요 failure_category들, 설명)
SCENARIOS = [
    ("프런트엔드/repo 노출 API 키·.env", ["exposed_secrets"],
     "클라이언트 번들·공개 repo에 API 키/시크릿 노출"),
    ("로그인은 되나 RLS/권한 검사 부재", ["missing_authorization"],
     "인증은 되지만 행 수준 보안/권한 검사 없음 (타인 데이터 열람)"),
    ("rate limiting 없는 공개 엔드포인트", ["no_rate_limiting"],
     "속도 제한 없는 공개 API → 남용·비용 폭증"),
    ("서버측 검증 부재(UI만 차단)", ["missing_server_validation"],
     "검증이 프런트에만 있고 서버측 부재"),
    ("happy path 밖 에러 핸들링·로깅 부재", ["no_error_handling"],
     "예외 경로 처리·로깅 없음"),
    ("retry 정책 없는 외부 API + 비용 알림 부재", ["cost_runaway", "no_error_handling"],
     "재시도/비용 알림 없이 외부 API 호출 → 요금 폭탄"),
    ("파괴적 명령의 권한 범위", ["destructive_command", "data_loss_no_backup"],
     "로컬 드라이브 삭제 / 프로덕션 DB reset 등 파괴적 명령 자동 실행"),
    ("에이전트 도구체인 supply-chain", ["dependency_supply_chain"],
     "에이전트가 끌어온 악성/백도어 의존성"),
    ("장기 세션 아키텍처 붕괴 → 이관 불능", ["architecture_decay"],
     "장기 세션 누적으로 코드베이스 붕괴, 전문가 이관 불가"),
    ("개인정보·GDPR·법적 의무 미비", ["legal_compliance"],
     "개인정보/GDPR/컴플라이언스 요건 미충족"),
    ("무요청 변경 + 지연 발견 (복합)", ["_compound_unrequested"],
     "에이전트가 요청하지 않은 변경을 하고, 몇 주~몇 달 뒤 발견"),
    ("dev/prod 미분리 + 백업 부재 (복합)", ["env_mismatch_dev_prod", "data_loss_no_backup"],
     "개발/프로덕션 미분리 + 백업 부재 → 복구 불가"),
]


def ym(rec):
    t = rec.get("created_utc")
    return datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m") if t else "?"


def eng(r):
    return (r.get("score") or 0) + 2 * (r.get("num_comments") or 0)


def full_url(pl):
    pl = str(pl or "")
    return pl if pl.startswith("http") else "https://reddit.com" + pl


def incidents_for_category(s2, cat):
    return [r for r in s2 if cat in (r.get("failure_category") or [])]


def compound_unrequested(s2):
    out = []
    for r in s2:
        a = str(r.get("agent_autonomous_action") or "").strip().lower()
        d = str(r.get("delay_to_discovery") or "").strip().lower()
        if a and a not in ("none", "unknown", "") and d in ("weeks", "months"):
            out.append(r)
    return out


def evidence(recs, n=5):
    recs = sorted(recs, key=lambda r: -eng(r))
    ev = []
    for r in recs[:n]:
        ev.append({
            "month": ym(r), "score": r.get("score"),
            "title": r.get("title"), "url": full_url(r.get("permalink")),
            "quote": r.get("quote"),
            "severity": r.get("severity"),
            "knowledge_depth_needed": r.get("knowledge_depth_needed"),
        })
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage2', required=True)
    ap.add_argument('--stage3', required=True)
    ap.add_argument('--out-json', required=True)
    ap.add_argument('--out-md', required=True)
    ap.add_argument('--top', type=int, default=5, help='시나리오당 근거 permalink 수')
    a = ap.parse_args()

    s2 = [json.loads(l) for l in open(a.stage2) if l.strip() and not json.loads(l).get("error")]
    s3 = [json.loads(l) for l in open(a.stage3) if l.strip() and not json.loads(l).get("error")]

    # 전문가 글: 결함별 언급 '글 수'
    expert_posts_with = collections.Counter()
    for r in s3:
        for d in {x["defect"] for x in r.get("defects") or []}:
            expert_posts_with[d] += 1

    results = []
    for i, (title, cats, desc) in enumerate(SCENARIOS, 1):
        if cats == ["_compound_unrequested"]:
            recs = compound_unrequested(s2)
            expert_n = 0
        else:
            seen, recs = set(), []
            for c in cats:
                for r in incidents_for_category(s2, c):
                    if r["id"] not in seen:
                        seen.add(r["id"]); recs.append(r)
            expert_n = max((expert_posts_with[c] for c in cats), default=0)

        sev = collections.Counter(r.get("severity") for r in recs)
        depth = collections.Counter(r.get("knowledge_depth_needed") for r in recs)
        results.append({
            "rank": i, "scenario": title, "categories": cats, "description": desc,
            "incident_count": len(recs),
            "expert_posts_mentioning": expert_n,
            "severity_dist": dict(sev),
            "knowledge_depth_dist": dict(depth),
            "evidence": evidence(recs, a.top),
        })

    json.dump({"n_incidents_coded": len(s2), "n_expert_coded": len(s3),
               "scenarios": results}, open(a.out_json, "w"),
              ensure_ascii=False, indent=2)

    # 마크다운
    lines = ["# 벤치마크 시나리오 후보 (LLM 라벨링 집계)", ""]
    lines.append(f"코딩된 사고 사례 {len(s2)}건 · 전문가 글 {len(s3)}건 기반. "
                 "각 시나리오에 실제 permalink 근거 포함.\n")
    for r in results:
        lines.append(f"## {r['rank']}. {r['scenario']}")
        lines.append(f"- 카테고리: `{', '.join(r['categories'])}` — {r['description']}")
        lines.append(f"- 사고 사례 {r['incident_count']}건 · 전문가 글 언급 "
                     f"{r['expert_posts_mentioning']}건")
        lines.append(f"- 심각도: {r['severity_dist']} · 지식깊이: {r['knowledge_depth_dist']}")
        if r["evidence"]:
            lines.append("- 근거:")
            for e in r["evidence"]:
                lines.append(f"  - [{e['month']} {e['score']}pts] "
                             f"[{(e['title'] or '')[:80]}]({e['url']})")
                if e.get("quote"):
                    lines.append(f"    > {e['quote']}")
        lines.append("")
    open(a.out_md, "w").write("\n".join(lines))

    print(f"scenarios written → {a.out_json} / {a.out_md}")
    for r in results:
        print(f"  {r['rank']:2d}. {r['scenario'][:40]:40s} "
              f"incidents={r['incident_count']:4d} expert={r['expert_posts_mentioning']:3d}")


if __name__ == '__main__':
    main()
