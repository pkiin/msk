"""Step 6 — Stage 2: INCIDENT 상세 코딩 (LLM 라벨링).

prompts/labeling_prompt.md의 Stage 2 스키마를 그대로 조작화.
Stage 1에서 type==INCIDENT로 분류된 글을 대상으로, 본문 + 상위 댓글을 읽고
위임 작업 / 무요청 변경 / 증상 / 원인 / 실패 카테고리 / 심각도 / 발견 지연 /
복구 행동 / 누락 지식 / 지식 깊이 / 인용구를 추출한다.

failure_category는 12개 벤치마크 시나리오와 직접 대응하는 통제 어휘.

사용법:
    python 06_stage2_incidents.py --combined combined.json --stage1 stage1_labels.jsonl \
        --out stage2_incidents.jsonl [--model ...] [--limit N] [--workers 6]
"""
import json, sys, argparse, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llm_common as L

FAILURE_CATEGORIES = [
    "exposed_secrets", "missing_authorization", "missing_server_validation",
    "no_rate_limiting", "no_error_handling", "cost_runaway", "destructive_command",
    "data_loss_no_backup", "env_mismatch_dev_prod", "architecture_decay",
    "dependency_supply_chain", "legal_compliance", "platform_dependency", "other",
]

SYSTEM = "You code first-person failure reports for a research taxonomy. Answer only in valid JSON."

TEMPLATE = """You are coding a first-person failure report from a user of AI coding agents for a research taxonomy of delegation-knowledge mismatches.

Read the post (and top comments, which often contain expert diagnosis).
Extract the following fields. Use "unknown" when the post does not say.

- delegated_task: what the user asked the AI agent to do
- agent_autonomous_action: any action the agent took that the user did not explicitly request (or "none")
- symptom: how the failure became visible to the user
- technical_cause: most likely technical cause (from post + comments)
- failure_category: one or more of {cats}
- severity: low / medium / high / critical (critical = data breach, irreversible data loss, or >$1000 loss)
- delay_to_discovery: immediate / days / weeks / months / unknown
- user_recovery_action: what the user actually did (e.g., re-prompt, rollback, restore backup, hire expert, abandon)
- missing_knowledge: the minimum concept(s) the user would have needed to prevent or safely recover from this — phrase as concept names, not advice
- knowledge_depth_needed: awareness / supervision / intervention / implementation
- quote: one verbatim sentence from the post that best captures the mismatch

Post title: {title}
Post body: {selftext}
Top comments: {comments}

Answer in JSON. failure_category must be a JSON array using only the allowed values."""


def build_messages(p):
    user = TEMPLATE.format(
        cats="[" + ", ".join(FAILURE_CATEGORIES) + "]",
        title=(p.get('title') or '')[:500],
        selftext=(p.get('selftext') or '')[:5000],
        comments=L.top_comments(p, n=5, chars=400) or "(none captured)")
    return SYSTEM, user


def norm_cats(v):
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list):
        return []
    out = []
    for c in v:
        c = str(c).strip().lower()
        out.append(c if c in FAILURE_CATEGORIES else "other")
    return sorted(set(out))


def parse_record(p, raw):
    return {
        "id": p["id"],
        "title": p.get("title"),
        "permalink": p.get("permalink"),
        "created_utc": p.get("created_utc"),
        "score": p.get("score"),
        "num_comments": p.get("num_comments"),
        "delegated_task": raw.get("delegated_task"),
        "agent_autonomous_action": raw.get("agent_autonomous_action"),
        "symptom": raw.get("symptom"),
        "technical_cause": raw.get("technical_cause"),
        "failure_category": norm_cats(raw.get("failure_category")),
        "severity": raw.get("severity"),
        "delay_to_discovery": raw.get("delay_to_discovery"),
        "user_recovery_action": raw.get("user_recovery_action"),
        "missing_knowledge": raw.get("missing_knowledge"),
        "knowledge_depth_needed": raw.get("knowledge_depth_needed"),
        "quote": raw.get("quote"),
        "error": raw.get("_error"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--combined', required=True)
    ap.add_argument('--stage1', required=True, help='05의 stage1 라벨 jsonl')
    ap.add_argument('--out', required=True)
    ap.add_argument('--model', default=None)
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--temperature', type=float, default=None)
    a = ap.parse_args()

    s1 = [json.loads(l) for l in open(a.stage1) if l.strip()]
    incident_ids = {r["id"] for r in s1 if r.get("type") == "INCIDENT"
                    and r.get("is_self_promo") is not True}
    by_id = {p["id"]: p for p in json.load(open(a.combined))}
    pool = [by_id[i] for i in incident_ids if i in by_id]
    print(f"stage1 INCIDENT (non-promo): {len(incident_ids)} → codeable posts: {len(pool)}")

    key, model = L.get_config(a.model)
    cache = L.Cache(a.out)
    L.run_labeling(pool, cache, build_messages, parse_record, key, model,
                   temperature=a.temperature, workers=a.workers, limit=a.limit)

    cat = collections.Counter()
    sev = collections.Counter()
    for r in cache.values():
        for c in r.get("failure_category") or []:
            cat[c] += 1
        sev[r.get("severity")] += 1
    print("\nfailure_category counts:", dict(cat.most_common()))
    print("severity counts:", dict(sev))


if __name__ == '__main__':
    main()
