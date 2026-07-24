# LLM 라벨링 프롬프트 (다음 단계용 — 이번 분석에는 미사용)

이번 인사이트 분석은 정규식 + 사람이 직접 읽는 방식으로만 진행했습니다.
아래는 그 결과(발견된 실패 유형·주의점)를 반영해 설계한, 본격 taxonomy 코딩
파이프라인의 제안 프롬프트입니다. 3단계로 나누는 이유: 홍보/밈 오염이 심해서
(제목 완전일치 재게시 2,615건, 월 40~84건 게시하는 홍보 계정 존재)
분류 전에 필터링이 필수이기 때문입니다.

전문가 검증: 각 단계 출력의 10~20% 무작위 표본을 사람이 독립 코딩하고
합의도(Cohen's kappa)를 보고할 것. 벤치마크 ground truth(최소 필요 개념,
안전한 첫 행동)는 순환 평가 비판을 피하기 위해 전수 전문가 검증 권장.

---

## Stage 1 — 게시물 유형 필터

```
You are labeling a Reddit post from r/vibecoding for a research corpus.

Classify the post into exactly one of:
- INCIDENT: first-person account of a concrete failure, loss, or near-miss
  the author experienced while building software with AI coding tools
- EXPERT_ADVICE: advice, review findings, or checklist written from claimed
  professional experience (e.g., "as a senior engineer", pentest results)
- QUESTION: the author is asking for help, guidance, or what to learn
- SHOWCASE: promoting or demonstrating the author's own product/app
- META: memes, jokes, industry talk, model comparisons, motivation posts
- SPAM: advertising, repost farming, or engagement bait

Also output:
- is_self_promo: true/false (does the post primarily drive traffic to a
  product/service owned by the author?)
- author_claims_nontechnical: true/false/unclear (explicit statements only,
  e.g. "I can't code", "no coding background")

Post title: {title}
Post body: {selftext}

Answer in JSON: {"type": ..., "is_self_promo": ..., "author_claims_nontechnical": ...}
```

## Stage 2 — INCIDENT 상세 코딩 (초안 논문 §8.1 주석 스키마)

```
You are coding a first-person failure report from a user of AI coding agents
for a research taxonomy of delegation-knowledge mismatches.

Read the post (and top comments, which often contain expert diagnosis).
Extract the following fields. Use "unknown" when the post does not say.

- delegated_task: what the user asked the AI agent to do
- agent_autonomous_action: any action the agent took that the user did not
  explicitly request (or "none")
- symptom: how the failure became visible to the user
- technical_cause: most likely technical cause (from post + comments)
- failure_category: one or more of
  [exposed_secrets, missing_authorization, missing_server_validation,
   no_rate_limiting, no_error_handling, cost_runaway, destructive_command,
   data_loss_no_backup, env_mismatch_dev_prod, architecture_decay,
   dependency_supply_chain, legal_compliance, platform_dependency, other]
- severity: low / medium / high / critical
  (critical = data breach, irreversible data loss, or >$1000 loss)
- delay_to_discovery: immediate / days / weeks / months / unknown
- user_recovery_action: what the user actually did
  (e.g., re-prompt, rollback, restore backup, hire expert, abandon)
- missing_knowledge: the minimum concept(s) the user would have needed to
  prevent or safely recover from this — phrase as concept names, not advice
- knowledge_depth_needed: awareness / supervision / intervention / implementation
  (awareness = knowing the risk exists; supervision = knowing what evidence
   to check; intervention = able to stop/rollback/escalate; implementation =
   able to write the fix)
- quote: one verbatim sentence from the post that best captures the mismatch

Post title: {title}
Post body: {selftext}
Top comments: {top_comments}

Answer in JSON.
```

## Stage 3 — EXPERT_ADVICE 결함 목록 추출

```
This post claims professional experience reviewing or fixing AI-built apps.
Extract every distinct defect class the author reports observing, mapped to:
[exposed_secrets, missing_authorization, missing_server_validation,
 no_rate_limiting, no_error_handling, cost_runaway, destructive_command,
 data_loss_no_backup, env_mismatch_dev_prod, architecture_decay,
 dependency_supply_chain, legal_compliance, other]

For each defect also extract:
- claimed_frequency: e.g. "all apps reviewed", "9 out of 10", "common", unknown
- author_credential_claim: e.g. "pentester", "10+ yrs engineering manager"

Answer in JSON list.
```

---

### 사용 시 주의 (이번 분석에서 확인된 함정)

1. **점수로 표본을 뽑지 말 것** — 상위권은 밈·이벤트(모델 출시, 만우절)가 지배.
   핵심 전문가 글이 1~24점에 묻혀 있었음.
2. **댓글을 반드시 포함** — 전문가 진단("Why does your dev box even have the
   credentials for production?")이 본문이 아니라 댓글에 있는 경우가 많음.
3. **재게시 dedupe를 라벨링 전에** — 동일 본문이 다른 점수로 반복 게시됨.
4. **자기식별 비개발자(1.4~3.4%)에 의존하지 말 것** — Stage 1의
   author_claims_nontechnical은 명시 발화만 기록하고, 비개발자 추정은
   별도 신호(용어 수준, 질문 내용)로 후속 추론할 것.
5. **모델 계열 분리** — 라벨링 LLM과 이후 평가 대상 시스템의 모델 계열을
   분리하거나, ground truth는 전문가 전수 검증으로 확정 (순환 평가 방지).
