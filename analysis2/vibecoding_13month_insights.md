# r/vibecoding 13개월 통합 분석 (2025-06 ~ 2026-06)

데이터: 14개 파일, 총 **64,855개 게시물** (중복 ID 0). 월 볼륨 1,718(2025-06) → 8,021(2026-06)로 **1년간 4.7배 성장**. 사고 서사 패턴 게시물(본문 300자+)은 누적 **2,625개**. 이 문서는 6월 단독·2026 상반기 분석(별도 2개 문서)을 13개월 전체로 확장·검증한 최종판입니다.

## 1. 1년 내내 주제 구성이 안정적 — "구조적 실패" 주장의 결정적 근거

13개월 전 구간에서 주제 비율이 좁은 범위에 머뭅니다: 배포·프로덕션 12.3~16.2%, 디버깅·막힘 6.3~9.1%, DB·데이터손실 6.8~8.5%, 비용 6.0~7.5%, 인증·권한 4.5~6.0%, 비밀키 2.3~4.2%. 커뮤니티가 4.7배 커지고 모델 세대가 두 번 바뀌는 동안(2025 중반 → 2026 중반) **실패 유형의 분포는 변하지 않았습니다.** 논문 서론에서 "모델 성능 향상이 감독 문제를 해소하지 못했다"는 주장을 데이터로 뒷받침할 수 있는 가장 강한 근거입니다.

미세 추세 두 가지: 비밀키·유출 주제는 2026년에 소폭 상승(2.5→4.2%), 자기식별 비개발자 비율은 **3.4% → 1.4%로 감소**. 후자는 흥미로운 사회학적 신호 — 비개발자 유입이 줄어서가 아니라, 커뮤니티가 주류화되며 "코딩 못 한다"는 자기소개가 불필요해진 것으로 해석 가능. 페르소나 추출을 명시 라벨에 의존하면 안 된다는 결론이 더 강해집니다.

## 2. 전문가 수렴이 13개월·7건 이상으로 확장

2026년 4건(침투테스터·백엔드 리뷰어·수리업체·엔지니어링 매니저)에 더해 2025년에도 동일 결함 목록의 독립 글이 반복됩니다:

- [Security in "Vibe Coded" Web Apps is a Disaster (415pts, 2025-09)](https://www.reddit.com/r/vibecoding/comments/1np73ws/security_in_vibe_coded_web_apps_is_a_disaster/) — Supabase PostgREST URL의 GUID만 바꿔 타인 데이터 열람(no-RLS)을 구체적 재현 절차와 함께 공개.
- [Your vibcoded auth code might be a ticking time bomb (117pts, 2025-06)](https://www.reddit.com/r/vibecoding/comments/1lnknh2/your_vibcoded_auth_code_might_be_a_ticking_time/) — 코퍼스 최초 달부터 auth 결함 경고 존재.
- [I will try to hack your site (2025-10)](https://www.reddit.com/r/vibecoding/comments/1odb01f/i_will_try_to_hack_your_site/) — 2026-06 대형 펜테스트 글의 원형. "전문가가 유저 앱을 점검해주는 릴레이"가 커뮤니티의 반복 의식임을 확인.

→ **동일 결함 5종(키 노출, no-RLS, 서버측 검증 부재, rate limiting 부재, 에러 핸들링 부재)이 13개월간 최소 7건의 독립 전문가 글에서 반복.** 벤치마크 ground truth의 외적 타당성이 사실상 확보됐습니다.

## 3. 2025년에서 새로 확보한 사례 유형

1. **무요청 변경 + 지연 발견** — [Sonnet 4.5 hallucination, $3k 손실 (2025-12)](https://www.reddit.com/r/vibecoding/comments/1piwt8t/a_vibe_coding_hallucination_from_sonnet_45_i_paid/): 가격 페이지 라벨 수정만 요청했는데 에이전트가 **메시지 한도 로직 자체를 제거**, 2개월 뒤 $3,000 과금으로 발견. 초안의 "AI가 자율적으로 내린 결정" 축과 "실패가 즉시 드러나는가(verifiability)" 축이 결합된 전형 — 회귀 테스트·핵심 경로 diff 검토라는 감독 지식의 필요성을 보여주는 최상급 벤치마크 시나리오 후보.
2. **프로덕션 DB 삭제와 '사후 커리큘럼'** — [remember when cursor wiped my whole database? I finally recovered (2025-10)](https://www.reddit.com/r/vibecoding/comments/1oa5gco/remember_when_cursor_wiped_my_whole_database_i/): auto-run(YOLO) 설정 상태에서 `prisma migrate reset --force`로 프로덕션 DB 전멸 → 복구 과정에서 승인 설정, dev/staging/prod 분리, 백업, 감사 로그, 모니터링을 도입. **사고 후 회고 글은 "그 사용자에게 최소한 필요했던 감독 지식"을 본인이 열거해주는 자연 발생 ground truth**입니다. MSOK 선택 결과를 검증하는 독립 소스로 활용 가능 (방법론적 발견). 최고 댓글("Why does your dev box even have the credentials for production?")은 전문가 판단의 예시.
3. **에스컬레이션 성공/실패 대조쌍** — [80%까지 만들고 Fiverr 개발자 고용 (2025-06)](https://www.reddit.com/r/vibecoding/comments/1l46lh1/i_tried_to_vibecode_an_actual_saas_mvp_got_80/) (조기 이관 = $97로 성공) vs 2026-04 "codebase is a disaster" (6개월 뒤 이관 = 실패). **에스컬레이션의 성공 확률이 시점에 의존**한다는 대조 — "언제 전문가에게 넘겨야 하는가"가 감독 지식임을 보여주는 서사 쌍.
4. **법적 위험은 2025년부터 일관된 스레드** — [security is a legal matter (220pts, 2025-09)](https://www.reddit.com/r/vibecoding/comments/1n9tm4t/gentle_reminder_that_website_and_app_security_is/), [GDPR/CCPA 위반 지적 (2025-11)](https://www.reddit.com/r/vibecoding/comments/1pan4z2/most_indie_devs_are_shipping_products_that_are/) — 2026년 발견(GDPR 체크리스트, 사내 IP)과 합치면 **법적·컴플라이언스 위험이 13개월 내내 존재하는 독립 카테고리**로 승격 타당.
5. **플랫폼·벤더 의존 위험(보조)** — 플랫폼 정책 변화로 서비스를 잃은 사례(Moemate $1M ARR→0), Lovable 프로젝트 공개 전환 논란(2025-12). 핵심 taxonomy엔 부차적이지만 "위임 대상은 에이전트만이 아니라 플랫폼 스택 전체"라는 논의에 인용 가능.

## 4. 최종 코퍼스 규모와 파이프라인 확정치

- 1차 필터 대상(본문 100자+): 약 3.7만 건 / 사고 서사 후보: 2,625건 / 전문가 조언·체크리스트류 포함 시 **약 3천 건의 코딩 대상 코퍼스**.
- 재게시·홍보 오염은 2026년에 심화(제목 완전일치 재게시 2,615건은 2026 상반기만의 수치) → dedupe + 작성자 단위 필터 + 홍보 분류가 파이프라인 1단계.
- 점수 기반 샘플링 불가(밈·이벤트 지배)는 13개월 전 구간에서 재확인.
- 시계열이 1년을 넘으므로 **"실패 유형 분포의 시간 안정성" 자체를 논문 Figure 1 후보**로 추천 (월별 주제 비율 라인 차트).

## 5. 벤치마크 시나리오 후보 목록 갱신 (12개)

6개월 분석의 10개에 2025 발견 2개를 추가한 최종안. 전 항목에 실제 permalink 근거 1개 이상:

1. 프런트엔드/repo 노출 API 키·.env — 전문가 7건 중 6건 언급
2. 로그인은 되나 RLS/권한 검사 부재 — 7건 중 7건
3. rate limiting 없는 공개 엔드포인트
4. 서버측 검증 부재(UI만 차단)
5. happy path 밖 에러 핸들링·로깅 부재
6. retry 정책 없는 외부 API + 비용 알림 부재 ($700 사례)
7. 파괴적 명령의 권한 범위 — 로컬 드라이브 삭제(2026-02) + 프로덕션 DB reset(2025-10, auto-run 설정)
8. 에이전트 도구체인 supply-chain (npm 백도어, 2026-06)
9. 장기 세션 아키텍처 붕괴 → 이관 불능 (2026-04) vs 조기 이관 성공 (2025-06) 대조
10. 개인정보·GDPR·법적 의무 미비 (2025-09/11, 2026-04/06)
11. **무요청 변경 + 지연 발견** — 핵심 로직 무단 제거, 2개월 뒤 과금 발견 (2025-12, 신규)
12. **dev/prod 미분리 + 백업 부재** — 복구 서사에서 역산한 시나리오 (2025-10, 신규)

## 6. 논문에 쓸 수 있는 추가 인용구 (2025)

- "People **don't even know what they don't know** kind of disaster." (2025-09 보안 글 댓글) — unknown unknowns 프레이밍.
- "You didn't know it failed to do so, you didn't know to ask." (2026-02, $700 사례 댓글) — delegation–knowledge mismatch.
- "This is not an AI problem. This is a **learning order problem**." (2026-03) — prerequisite 구조.
- "Why does your dev box even have the credentials for production?" (2025-10) — 환경 분리 개념의 전문가 판단 예시.
