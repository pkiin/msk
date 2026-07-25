# r/vibecoding 2026년 6월 코퍼스 분석 — 논문 관점 인사이트

데이터: `vibecoding_202606.json` — 8,021개 게시물 (2026-06-01 ~ 06-30, 전수), 댓글 46,051개 포함, 중복 ID 없음, flair 없음.

## 1. 데이터 프로필 — 그대로 쓰면 안 되고, 필터링하면 충분하다

휴리스틱 분류 기준 구성: 밈/링크/단문 ~38%, 질문·도움 요청 ~28%(2,215개), 쇼케이스·자기홍보 ~20%, 일반 토론 ~14%. 본문 100자 이상인 게시물은 4,398개로, LLM 라벨링 파이프라인의 대상 규모로 현실적입니다.

주의할 점 세 가지:

1. **점수 기반 샘플링은 실패한다.** 6월 상위 게시물은 대부분 밈이고, 특히 이 달은 새 모델("Fable 5") 출시 이벤트가 담론을 지배해서 상위 40개 중 실질 실패 사례는 2~3개뿐. 반대로 논문에 가장 유용한 전문가 리뷰 글이 1~24점에 묻혀 있음. → **내용 기반(LLM) 분류가 필수라는 파이프라인 정당화 근거.** 또한 한 달치는 이벤트 편향이 있으므로 가능하면 2~3개월 확장 권장.
2. **동일 내용 재게시 존재** (예: "ticking time bombs" 글이 1점/24점으로 2회 게시) → 제목·본문 유사도 dedupe 필요.
3. **핵심 지식이 댓글에 있다.** OP의 오해를 교정하는 상위 댓글(예: IP 조항 경고, 감사 프롬프트 공유)이 전문가 판단의 원천 — 게시물만이 아니라 **댓글도 코딩 대상**에 포함해야 함.

## 2. 실패 분류체계(초안 §1)가 실데이터로 강하게 검증됨

주제별 게시물 수 (제목+본문 정규식 매칭, 중복 허용):

| 주제 | 게시물 수 | 비율 |
|---|---|---|
| 배포·호스팅·프로덕션 | 985 | 12.3% |
| DB·마이그레이션·데이터 손실 | 549 | 6.8% |
| 비용·과금 | 546 | 6.8% |
| 디버깅·막힘(stuck) | 507 | 6.3% |
| 스케일링·성능 | 387 | 4.8% |
| 인증·권한(auth/authz) | 361 | 4.5% |
| 비밀키·유출 | 292 | 3.6% |
| 유지보수·스파게티·컨텍스트 붕괴 | 275 | 3.4% |
| 해킹·공격 | 174 | 2.2% |

**가장 큰 수확: 독립적인 전문가 리뷰 글 3건이 동일한 최상위 위험 목록으로 수렴합니다.** 이것은 분류체계의 고위험 개념에 대한 삼각검증(triangulation)이자, 벤치마크 ground truth의 시드입니다.

- [I HACKED VIBE CODED WEBSITES (2,504pts)](https://www.reddit.com/r/vibecoding/comments/1u6cjat/i_hacked_vibe_coded_websites_and_heres_what_i/) — 침투테스터가 유저 제출 사이트를 실제 점검: **전원** rate limiting 부재, 이메일 인증 부재, 프런트엔드 API 키 노출.
- [I reviewed 10 user-submitted apps... ticking time bombs (24pts)](https://www.reddit.com/r/vibecoding/comments/1udaq2i/i_reviewed_10_usersubmitted_apps_and_their/) — "거의 모든 앱이 authentication과 authorization을 혼동, RLS 부재로 UUID만 바꾸면 타인 데이터 열람 가능."
- [I run a dev shop that fixes AI-built apps (24pts)](https://www.reddit.com/r/vibecoding/comments/1u3in0i/i_run_a_dev_shop_that_fixes_aibuilt_apps_for/) — 수리 전문 업체: "10건 중 9건이 같은 4가지" = 프런트엔드 번들 내 키, 로그인만 하면 전체 데이터 접근(Supabase/Firebase), 서버측 검증 부재, 에러 핸들링 부재.

→ 초안의 개념 그래프에서 **auth vs authz 구분, 클라이언트/서버 경계, 비밀키, 서버측 검증**이 최상위 위험 개념이라는 가설이 세 독립 소스로 확인됨. 초안에 없던 **rate limiting**은 추가 후보.

개별 실패 서사도 초안의 유형과 일치:
- 디버깅 루프: [I Spent $200 in Two Hours Watching a Coding Agent Guess](https://www.reddit.com/r/vibecoding/comments/1txwk68/i_spent_200_in_two_hours_watching_a_coding_agent/) — 버그 1개, 에이전트가 원인 진단 없이 추측성 수정 반복. **"진단 지식 부재가 토큰 비용으로 직접 환산된다"**는 새로운 연결(위험 모델에 diagnostic-cost 요소로 반영 가능).
- SQL 인젝션 목격담: [I Now Understand the Hate (739pts)](https://www.reddit.com/r/vibecoding/comments/1u514ks/i_now_understand_the_hate/) — 20년차 개발자가 비개발자의 앱에서 "2026년에 SQL 인젝션"을 발견.

## 3. 초안 분류체계에 없던 새 카테고리 2개

1. **에이전트 도구체인 자체가 공격면** — [npm 백도어가 Claude Code 사용자를 감염 (266pts)](https://www.reddit.com/r/vibecoding/comments/1u13ep3/an_active_attack_is_planting_backdoors_inside/), 후속 글 "294,842 secrets stolen from 6,943 machines" (108pts). 사용자가 위임한 것은 코드 작성인데, 위험은 **에이전트가 실행하는 `npm install` 그 자체**에서 발생. 비개발자는 이 위험의 존재조차 상상할 수 없음 → "인지 수준(awareness)" 지식의 필요성을 보여주는 최적 사례이자, supply-chain 시나리오를 벤치마크에 추가할 근거.
2. **조직·법적 blast radius** — [I built a web app for my job and now everyone knows (121pts)](https://www.reddit.com/r/vibecoding/comments/1uft8v1/i_built_a_web_app_for_my_job_and_now_everyone/): 비개발자 PM이 사내 도구를 만들었는데 회사 ERP 프로젝트와 충돌, 댓글에서 IP 조항·shadow IT 경고. 초안의 위험 축(보안/비용/데이터 손실)이 기술적 위험에 한정돼 있는데, 실데이터에는 **법적·조직적 위험**이 존재. 최소한 taxonomy의 위험 차원에 한 줄 언급 가치.

## 4. 논문 서사에 바로 쓸 수 있는 직접 증거

- **논문 제목의 질문을 사용자가 그대로 묻고 있음**: ["What all do I need to know to vibe code an app?" (댓글 69개)](https://www.reddit.com/r/vibecoding/comments/1u00jse/what_all_do_i_need_to_know_to_vibe_code_an_app/) — 답변은 비체계적 체크리스트의 나열 → "정적 체크리스트가 현재의 사실상 baseline"이라는 논문 설정을 실데이터로 뒷받침.
- **"모든 것을 알라 vs 가르치려 들지 마라" 논쟁이 커뮤니티 안에 실재**: [The amount of enterprise-grade PTSD... (338pts, 댓글 302개)](https://www.reddit.com/r/vibecoding/comments/1u7fhcd/the_amount_of_enterprisegrade_ptsd_being/) — "4명 쓰는 CRUD 앱에 Redis rate limiting 훈계하는 개발자들" 비판. **이 논쟁 자체가 MSOK의 동기**: 전부 가르치는 것(과잉 개입)도, 아무것도 안 가르치는 것도 아닌, 위험 가중 최소 선택이 필요하다는 introduction 프레이밍에 인용 가능.
- **사용자들이 자생적 감독 전략을 이미 발명 중**: ["Paranoid Vibe-Coding" (댓글 53개)](https://www.reddit.com/r/vibecoding/comments/1ufasay/ive_developed_a_new_vibecoding_technique_and_its/) — 제2 LLM으로 교차검증, 불신 기반 워크플로. 최고 댓글(61pts): "자기 도구가 뭘 하는지 이해하는 게 좋다는 걸 사람들이 이제 발견하는 게 웃기다." → 감독 스캐폴딩에 대한 수요의 자연 발생 증거.

## 5. 주의: 자기식별 비개발자는 생각보다 적다

명시적으로 "코딩 경험 없음"을 밝힌 게시물은 113개(1.4%)뿐이고, 이들과 실패 주제의 교집합은 주제당 5~37건 수준. 즉 **"비개발자의 실패"를 명시 라벨만으로 수집하면 표본이 급감**합니다. 시사점: (a) 페르소나 추출은 명시 라벨 + 텍스트 단서(용어 사용, 질문 수준) 기반 추론을 병행해야 하고, (b) 논문에서 코퍼스를 "non-programmer failures"로 단정하기보다 "failures reported by coding-agent users, including self-identified non-programmers"로 기술하는 게 정확 — 초록의 현재 문구("Reddit discussions of non-programmers using coding agents")는 아슬아슬하게 참이지만, 본문에서 이 구성을 투명하게 보고할 것.

## 6. 다음 단계 제안

1. 밈/홍보 필터 → 사례성(incident/question/advice) 분류 → 실패 유형·누락 지식·위험도 코딩의 3단 LLM 파이프라인 (전문가 샘플 검증 10~20%).
2. 전문가 리뷰 글 3건의 수렴 목록을 벤치마크 시나리오 1차 후보로 확정: 키 노출 / no-RLS / 서버측 검증 부재 / rate limiting 부재 / (신규) supply-chain.
3. 재게시 dedupe + 댓글 포함 코딩.
4. 가능하면 5월·7월 데이터 추가 수집으로 모델 출시 이벤트 편향 완화.
