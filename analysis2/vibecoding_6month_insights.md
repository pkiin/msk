# r/vibecoding 2026년 1–6월 코퍼스 분석 (6개월 통합)

데이터: 7개 파일(1~6월, 5월은 2분할) 총 **43,876개 게시물**, 파일 간 중복 ID 0, 월별 5,319 → 8,350개로 성장(1월 대비 6월 +51%). 6월 단독 분석(별도 문서)의 후속으로, 6개월 전체에서 검증한 내용입니다.

## 1. 핵심 결론: 6월의 발견이 6개월 내내 재현된다

**주제 비율이 놀랍도록 안정적입니다.** 배포·프로덕션 12~15%, 디버깅·막힘 6~8%, DB·데이터 손실 7~8%, 비용 6~8%, 인증·권한 4.5~6%, 비밀키 3.3~4.2% — 매달 거의 동일. 상위 게시물은 매달 밈과 이벤트(4월 만우절, 6월 모델 출시)가 지배하지만, **실패 담론은 이벤트와 무관한 안정적 배경 신호**입니다. → 논문에서 "일시적 유행이 아니라 구조적으로 반복되는 실패"라고 주장할 수 있는 근거이며, 한 달 표본이어도 대표성 문제가 크지 않음을 보여줍니다 (그래도 6개월 전체 사용 권장).

**실질 사례 규모도 충분합니다.** 사고 서사 패턴에 걸리는 게시물(본문 300자 이상)이 6개월 누적 **1,845개** (월 215→400개 추세 증가). 본문 100자 이상 게시물은 25,027개. 분류체계 코딩 대상으로 수백~천 단위 corpus가 확보됩니다.

## 2. 전문가 리뷰 수렴이 "4중 삼각검증"으로 강화됨

6월 분석에서 발견한 전문가 리뷰 3건에 더해, 5월에 독립적인 4번째 글을 확인:

- [I reviewed 3 vibe-coded apps as a senior engineer (287pts, 5월)](https://www.reddit.com/r/vibecoding/comments/1tepu7n/i_reviewed_3_vibecoded_apps_as_a_senior_engineer/) — 10년+ 엔지니어링 매니저: **"모든 앱에서" (1) .env/키가 repo에 커밋됨, (2) RLS 최소 1개 테이블 오설정, (3) 모든 엔드포인트 rate limiting 부재, (4) happy path 밖 에러 핸들링 전무.**

→ 서로 다른 달, 서로 다른 저자의 전문가 점검 4건(침투테스터·백엔드 리뷰어·수리업체·엔지니어링 매니저)이 **동일한 4~5개 결함으로 수렴**: 키 노출, auth≠authz(no-RLS), 서버측 검증 부재, rate limiting 부재, 에러 핸들링 부재. 벤치마크 시나리오 1차 후보이자 taxonomy 고위험 개념의 ground truth 시드로 이보다 좋을 수 없습니다.

추가로 ["Vibe coding tricked me into thinking I shipped a product" (996pts, 5월)](https://www.reddit.com/r/vibecoding/comments/1tg7v1e/vibe_coding_tricked_me_into_thinking_i_shipped_a/)는 실제 사용자 유입 후 위 결함들이 연쇄 발화한 1인칭 서사 + "런치 트윗에 안 나오는 11개 누락 레이어" 목록 — **프로토타입–프로덕션 격차 카테고리의 대표 사례**.

## 3. 새로 확인된 taxonomy 요소 (1–5월에서)

1. **에이전트의 파괴적 로컬 실행 + 권한 범위(permission scoping)** — [GPT 5.3 Codex wiped my entire F: drive (775pts, 2월)](https://www.reddit.com/r/vibecoding/comments/1r96647/gpt_53_codex_wiped_my_entire_f_drive_with_a/): 리브랜딩 작업 중 이스케이프 버그로 `rmdir /s /q F:\` 실행, 드라이브 전체 삭제. 본인 인정: "full access를 준 건 내 잘못". → blast radius가 프로젝트를 넘어 **로컬 환경 전체**로 확장될 수 있고, "에이전트에게 어떤 권한을 줬는가"가 비개발자가 알아야 할 독립 개념임을 보여줌. 초안의 가역성 축과 결합되는 신규 개념(sandbox/권한/백업).
2. **비용 폭주의 메커니즘 = 위임–지식 불일치의 전형** — [Trusting AI cost me over USD 700 (2월)](https://www.reddit.com/r/vibecoding/comments/1qvclj0/trusting_ai_cost_me_over_usd_700/): 비개발자가 3일 자리 비운 사이 retry 정책 없는 코드가 이미지 API를 $700+ 소진. 최고 댓글이 논문 서사를 그대로 요약: **"You didn't know it failed to do so, you didn't know to ask."** (무엇을 요구해야 하는지조차 모르는 상태 = delegation–knowledge mismatch의 인용구 후보).
3. **"학습 순서 문제"라는 커뮤니티 자체 진단** — [waitlist 이메일 프런트엔드 노출 (504pts, 3월)](https://www.reddit.com/r/vibecoding/comments/1ryn86h/vibe_code_so_hard_your_entire_waitlist_is_visible/): "This is not an AI problem. **This is a learning order problem.**" + "know what NOT to vibe" — prerequisite 순서와 "무엇을 계속 위임해도 되는가" 프레이밍이 커뮤니티 언어로 이미 존재.
4. **유지보수 부채의 종착점 = 전문가 이관 실패** — [vibe coded for 6 months. my codebase is a disaster (1,248pts, 4월)](https://www.reddit.com/r/vibecoding/comments/1su03dk/vibe_coded_for_6_months_my_codebase_is_a_disaster/): 매출 나는 앱인데 개발자 온보딩 시도가 실패("what is this"). → 에스컬레이션 가능성 자체가 감독 지식에 의존함을 보여주는 사례 (초안의 escalation 개념 보강).
5. **법적·컴플라이언스 위험 재확인** — [If you're about to launch... read this first (757pts, 4월)](https://www.reddit.com/r/vibecoding/comments/1sthzcj/if_youre_about_to_launch_a_vibe_coded_app_read/): 20년차 개발자의 체크리스트 1번이 코드가 아니라 **GDPR·개인정보 정책**. 6월의 조직·IP 사례와 함께 비기술 위험 차원의 두 번째 증거.

## 4. 방법론 업데이트 (6월 분석 대비 추가)

- **재게시/스팸 규모가 큼**: 제목 완전일치 재게시가 6개월간 2,615건, 최다 게시 작성자는 월 40~84건 수준(홍보 계정 추정). → dedupe에 더해 **작성자 단위 필터링** 필요.
- **밈 이벤트는 매달 있다**: 4월 만우절, 6월 모델 출시 등 매달 상위권은 이벤트성. 점수 기반 샘플링 불가 결론이 6개월 전체에서 재확인됨.
- **자기식별 비개발자는 꾸준히 1.4~2.2%**: 6개월 어디서도 늘지 않음. 페르소나 구축 시 명시 라벨 + 텍스트 단서 추론 병행이 필수라는 6월 결론 유지.
- 수집 규모 참고: 실질 코딩 대상(사고 서사 1,845 + 전문가 조언/체크리스트 글)을 합치면 **약 2천 건 규모의 1차 코퍼스**가 현실적. LLM 라벨링 + 전문가 10~20% 샘플 검증 파이프라인에 적합한 크기.

## 5. 벤치마크 시나리오 후보 (6개월 데이터 기준 최종안)

전문가 4중 수렴 + 고빈도 사고 서사 기준으로, 초안 §8.2 목록을 다음과 같이 갱신 제안:

1. 프런트엔드/repo에 노출된 API 키 (.env 커밋 포함) — 4/4 전문가 언급
2. 로그인은 되지만 RLS/권한 검사 부재 — 4/4
3. rate limiting 없는 공개 엔드포인트 (비용·가용성) — 3/4
4. 서버측 검증 부재 (UI만 막고 API는 열림) — 2/4
5. happy path 밖 에러 핸들링·로깅 부재 — 2/4
6. retry 정책 없는 외부 API 호출 + 비용 알림 부재 ($700 사례)
7. 파괴적 명령의 권한 범위 (드라이브 삭제 사례; 신규)
8. 에이전트 도구체인 supply-chain (npm 백도어; 6월 발견)
9. 장기 세션 아키텍처 붕괴 → 전문가 이관 불능 (6개월 스파게티 사례)
10. 개인정보·GDPR 미비 (법적 위험; 신규 차원)

각 항목에 실제 Reddit 사례 permalink가 1개 이상 연결되어 있어, "실세계 근거 기반 시나리오"라는 주장이 가능합니다.
