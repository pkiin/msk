# 벤치마크 시나리오 후보 (LLM 라벨링 집계)

코딩된 사고 사례 74건 · 전문가 글 193건 기반. 각 시나리오에 실제 permalink 근거 포함.

## 1. 프런트엔드/repo 노출 API 키·.env
- 카테고리: `exposed_secrets` — 클라이언트 번들·공개 repo에 API 키/시크릿 노출
- 사고 사례 11건 · 전문가 글 언급 99건
- 심각도: {'critical': 7, 'high': 4} · 지식깊이: {'supervision': 7, 'implementation': 1, 'intervention': 2, 'awareness': 1}
- 근거:
  - [2026-03 67pts] [My girlfriend is pregnant and i might get fired tomorrow for using ai at work](https://www.reddit.com/r/vibecoding/comments/1ru0lac/my_girlfriend_is_pregnant_and_i_might_get_fired/)
    > But today i found out the tool had been logging full session traces to a temp directory that got picked up by our staging server's sync, database credentials, an api key for our payment processor, just sitting there since tuesday and i have no idea if anyone's accessed it yet.
  - [2025-10 8pts] [Vibecoding saved me from burnout, then nearly destroyed my reputation](https://www.reddit.com/r/vibecoding/comments/1o290ix/vibecoding_saved_me_from_burnout_then_nearly/)
    > Then the security audit hit.
  - [2026-03 85pts] [⚠️🚨 Security note to all vibecoders. Polymarket Copytrading scripts on Github ar](https://www.reddit.com/r/vibecoding/comments/1s57ye2/security_note_to_all_vibecoders_polymarket/)
    > When I had deposited 500$ into my Polymarket account, it got drained within 10 minutes.
  - [2026-05 0pts] [A real developer looked at my vibe coded app today. I need to talk about what ha](https://www.reddit.com/r/vibecoding/comments/1tk97sa/a_real_developer_looked_at_my_vibe_coded_app/)
    > first thing he finds is my API keys just chilling in the code.
  - [2026-04 19pts] [Vibecoded my first app: hit every beginner mistake so you don’t have to](https://www.reddit.com/r/vibecoding/comments/1stk0t5/vibecoded_my_first_app_hit_every_beginner_mistake/)
    > Env. Files, what is that?: it's something you shouldn't reveal to the public, learned it the hard way

## 2. 로그인은 되나 RLS/권한 검사 부재
- 카테고리: `missing_authorization` — 인증은 되지만 행 수준 보안/권한 검사 없음 (타인 데이터 열람)
- 사고 사례 13건 · 전문가 글 언급 100건
- 심각도: {'high': 5, 'critical': 7, 'medium': 1} · 지식깊이: {'supervision': 8, 'intervention': 2, 'implementation': 2, 'awareness': 1}
- 근거:
  - [2026-05 0pts] [A real developer looked at my vibe coded app today. I need to talk about what ha](https://www.reddit.com/r/vibecoding/comments/1tk97sa/a_real_developer_looked_at_my_vibe_coded_app/)
    > first thing he finds is my API keys just chilling in the code.
  - [2026-05 0pts] [I was vibe coding in 2021 before it had a name. 43 paying customers. Dead by Day](https://www.reddit.com/r/vibecoding/comments/1tt1hee/i_was_vibe_coding_in_2021_before_it_had_a_name_43/)
    > My authorization logic was held together with duct tape.
  - [2026-04 19pts] [Vibecoded my first app: hit every beginner mistake so you don’t have to](https://www.reddit.com/r/vibecoding/comments/1stk0t5/vibecoded_my_first_app_hit_every_beginner_mistake/)
    > Env. Files, what is that?: it's something you shouldn't reveal to the public, learned it the hard way
  - [2026-06 3pts] [My AI-built app was leaking every user’s data and it looked completely fine](https://www.reddit.com/r/vibecoding/comments/1tvlr1t/my_aibuilt_app_was_leaking_every_users_data_and/)
    > My Supabase tables had row level security off.
  - [2026-05 0pts] [Made a password manager but it got hacked, i need advice](https://www.reddit.com/r/vibecoding/comments/1t0rgxz/made_a_password_manager_but_it_got_hacked_i_need/)
    > someone malicious found it and hacked it, i don't know what was lost or what happened, all I know is that they took over my vps instances and deployed crypto miners on them which i've taken down.

## 3. rate limiting 없는 공개 엔드포인트
- 카테고리: `no_rate_limiting` — 속도 제한 없는 공개 API → 남용·비용 폭증
- 사고 사례 3건 · 전문가 글 언급 51건
- 심각도: {'high': 2, 'medium': 1} · 지식깊이: {'implementation': 1, 'supervision': 1, 'awareness': 1}
- 근거:
  - [2025-10 8pts] [Vibecoding saved me from burnout, then nearly destroyed my reputation](https://www.reddit.com/r/vibecoding/comments/1o290ix/vibecoding_saved_me_from_burnout_then_nearly/)
    > Then the security audit hit.
  - [2025-09 15pts] [My 2 Days Experience With ZenCoder](https://www.reddit.com/r/vibecoding/comments/1nav54a/my_2_days_experience_with_zencoder/)
    > Each query consumes an incredible amount of credits.
  - [2026-05 1pts] [The exact moment my vibe coded app turned into a nightmare](https://www.reddit.com/r/vibecoding/comments/1tr40we/the_exact_moment_my_vibe_coded_app_turned_into_a/)
    > Everything worked perfectly until Monday morning when I got about twenty concurrent users.

## 4. 서버측 검증 부재(UI만 차단)
- 카테고리: `missing_server_validation` — 검증이 프런트에만 있고 서버측 부재
- 사고 사례 7건 · 전문가 글 언급 85건
- 심각도: {'high': 3, 'critical': 3, 'medium': 1} · 지식깊이: {'implementation': 3, 'supervision': 3, 'intervention': 1}
- 근거:
  - [2025-12 120pts] [A vibe coding hallucination from Sonnet 4.5 I paid $3k for](https://www.reddit.com/r/vibecoding/comments/1piwt8t/a_vibe_coding_hallucination_from_sonnet_45_i_paid/)
    > I had asked to change a label on the pricing page about the plan’s limits.
  - [2026-04 179pts] [The one thing I shouldn't have vibe coded...](https://www.reddit.com/r/vibecoding/comments/1str573/the_one_thing_i_shouldnt_have_vibe_coded/)
    > My create-checkout endpoint had zero checks for whether the customer already had an active subscription.
  - [2025-10 8pts] [Vibecoding saved me from burnout, then nearly destroyed my reputation](https://www.reddit.com/r/vibecoding/comments/1o290ix/vibecoding_saved_me_from_burnout_then_nearly/)
    > Then the security audit hit.
  - [2026-05 0pts] [I was vibe coding in 2021 before it had a name. 43 paying customers. Dead by Day](https://www.reddit.com/r/vibecoding/comments/1tt1hee/i_was_vibe_coding_in_2021_before_it_had_a_name_43/)
    > My authorization logic was held together with duct tape.
  - [2026-05 0pts] [Made a password manager but it got hacked, i need advice](https://www.reddit.com/r/vibecoding/comments/1t0rgxz/made_a_password_manager_but_it_got_hacked_i_need/)
    > someone malicious found it and hacked it, i don't know what was lost or what happened, all I know is that they took over my vps instances and deployed crypto miners on them which i've taken down.

## 5. happy path 밖 에러 핸들링·로깅 부재
- 카테고리: `no_error_handling` — 예외 경로 처리·로깅 없음
- 사고 사례 0건 · 전문가 글 언급 58건
- 심각도: {} · 지식깊이: {}

## 6. retry 정책 없는 외부 API + 비용 알림 부재
- 카테고리: `cost_runaway, no_error_handling` — 재시도/비용 알림 없이 외부 API 호출 → 요금 폭탄
- 사고 사례 7건 · 전문가 글 언급 58건
- 심각도: {'medium': 2, 'critical': 1, 'high': 4} · 지식깊이: {'awareness': 2, 'supervision': 4, 'implementation': 1}
- 근거:
  - [2025-12 120pts] [A vibe coding hallucination from Sonnet 4.5 I paid $3k for](https://www.reddit.com/r/vibecoding/comments/1piwt8t/a_vibe_coding_hallucination_from_sonnet_45_i_paid/)
    > I had asked to change a label on the pricing page about the plan’s limits.
  - [2026-04 97pts] [Claude Code Scam (Tested & Proofed)](https://www.reddit.com/r/vibecoding/comments/1sb73h4/claude_code_scam_tested_proofed/)
    > it directly consumed ~\$20.
  - [2025-06 44pts] [AI wrote my map logic. I got a $400 Google Cloud bill. Oops. (Watch out...)](https://www.reddit.com/r/vibecoding/comments/1lkkybi/ai_wrote_my_map_logic_i_got_a_400_google_cloud/)
    > Turns out:
  - [2025-09 15pts] [My 2 Days Experience With ZenCoder](https://www.reddit.com/r/vibecoding/comments/1nav54a/my_2_days_experience_with_zencoder/)
    > Each query consumes an incredible amount of credits.
  - [2026-01 2pts] [I burned $300 on Vercel before realizing my infra was fighting me](https://www.reddit.com/r/vibecoding/comments/1qolglu/i_burned_300_on_vercel_before_realizing_my_infra/)
    > Before I really understood what was happening, I’d burned about $300.

## 7. 파괴적 명령의 권한 범위
- 카테고리: `destructive_command, data_loss_no_backup` — 로컬 드라이브 삭제 / 프로덕션 DB reset 등 파괴적 명령 자동 실행
- 사고 사례 19건 · 전문가 글 언급 29건
- 심각도: {'critical': 10, 'high': 9} · 지식깊이: {'supervision': 13, 'intervention': 1, 'awareness': 3, 'implementation': 2}
- 근거:
  - [2026-02 775pts] [GPT 5.3 Codex wiped my entire F: drive with a single character escaping bug](https://www.reddit.com/r/vibecoding/comments/1r96647/gpt_53_codex_wiped_my_entire_f_drive_with_a/)
    > It deleted my project, my Docker data, everything on the drive.
  - [2025-06 0pts] [I need help!!](https://www.reddit.com/r/vibecoding/comments/1lkonod/i_need_help/)
    > When I tried implementing the backend, I ended up losing the entire project.
  - [2026-01 0pts] [Had a potential $500k ARR lifestyle app yesterday. Now all I have is frustration](https://www.reddit.com/r/vibecoding/comments/1qdk8ic/had_a_potential_500k_arr_lifestyle_app_yesterday/)
    > For every little thing I tried to fix, 5 things got broken.
  - [2026-04 0pts] [Well… I just destroyed my own project](https://www.reddit.com/r/vibecoding/comments/1svmxnl/well_i_just_destroyed_my_own_project/)
    > Then I asked a runable AI tool to clean things up a bit — just remove unused functions and double-check before deleting anything.
  - [2026-05 0pts] [An AI wiped out all my customers and I have no idea how to fix it because I can'](https://www.reddit.com/r/vibecoding/comments/1tqiehs/an_ai_wiped_out_all_my_customers_and_i_have_no/)
    > Then I asked the AI to "clean up" something in my code.

## 8. 에이전트 도구체인 supply-chain
- 카테고리: `dependency_supply_chain` — 에이전트가 끌어온 악성/백도어 의존성
- 사고 사례 1건 · 전문가 글 언급 13건
- 심각도: {'critical': 1} · 지식깊이: {'supervision': 1}
- 근거:
  - [2026-03 85pts] [⚠️🚨 Security note to all vibecoders. Polymarket Copytrading scripts on Github ar](https://www.reddit.com/r/vibecoding/comments/1s57ye2/security_note_to_all_vibecoders_polymarket/)
    > When I had deposited 500$ into my Polymarket account, it got drained within 10 minutes.

## 9. 장기 세션 아키텍처 붕괴 → 이관 불능
- 카테고리: `architecture_decay` — 장기 세션 누적으로 코드베이스 붕괴, 전문가 이관 불가
- 사고 사례 23건 · 전문가 글 언급 88건
- 심각도: {'medium': 13, 'high': 7, 'critical': 2, 'low': 1} · 지식깊이: {'supervision': 19, 'implementation': 2, 'intervention': 1, 'awareness': 1}
- 근거:
  - [2026-04 1248pts] [vibe coded for 6 months. my codebase is a disaster.](https://www.reddit.com/r/vibecoding/comments/1su03dk/vibe_coded_for_6_months_my_codebase_is_a_disaster/)
    > 6 months of cursor and lovable and bolt.
  - [2026-02 320pts] [AI wrote half my code and now I regret everything](https://www.reddit.com/r/vibecoding/comments/1r6zm8x/ai_wrote_half_my_code_and_now_i_regret_everything/)
    > Finally reviewed the code today absolute mess.
  - [2025-09 86pts] [Anyone else tired of starting vibe coding projects that turn into complete disas](https://www.reddit.com/r/vibecoding/comments/1nq2clq/anyone_else_tired_of_starting_vibe_coding/)
    > The PRD said WHAT to build, but Cursor was constantly guessing HOW to build it, and those guesses kept changing.
  - [2025-10 8pts] [Vibecoding saved me from burnout, then nearly destroyed my reputation](https://www.reddit.com/r/vibecoding/comments/1o290ix/vibecoding_saved_me_from_burnout_then_nearly/)
    > Then the security audit hit.
  - [2026-03 0pts] [Vibecoding ruined me](https://www.reddit.com/r/vibecoding/comments/1romxua/vibecoding_ruined_me/)
    > I’ve spent more than $$60k, with a clear vision and goals and no vibe coding tool yet can tell me if it’s completely functions.

## 10. 개인정보·GDPR·법적 의무 미비
- 카테고리: `legal_compliance` — 개인정보/GDPR/컴플라이언스 요건 미충족
- 사고 사례 3건 · 전문가 글 언급 42건
- 심각도: {'critical': 3} · 지식깊이: {'implementation': 1, 'supervision': 2}
- 근거:
  - [2026-03 67pts] [My girlfriend is pregnant and i might get fired tomorrow for using ai at work](https://www.reddit.com/r/vibecoding/comments/1ru0lac/my_girlfriend_is_pregnant_and_i_might_get_fired/)
    > But today i found out the tool had been logging full session traces to a temp directory that got picked up by our staging server's sync, database credentials, an api key for our payment processor, just sitting there since tuesday and i have no idea if anyone's accessed it yet.
  - [2025-07 129pts] [$1M+ ARR → $0 overnight... here's how I lost my AI platform with 6M users (Full ](https://www.reddit.com/r/vibecoding/comments/1mdr006/1m_arr_0_overnight_heres_how_i_lost_my_ai/)
    > By the time we knew what happened, it was over.
  - [2026-06 3pts] [My AI-built app was leaking every user’s data and it looked completely fine](https://www.reddit.com/r/vibecoding/comments/1tvlr1t/my_aibuilt_app_was_leaking_every_users_data_and/)
    > My Supabase tables had row level security off.

## 11. 무요청 변경 + 지연 발견 (복합)
- 카테고리: `_compound_unrequested` — 에이전트가 요청하지 않은 변경을 하고, 몇 주~몇 달 뒤 발견
- 사고 사례 11건 · 전문가 글 언급 0건
- 심각도: {'medium': 3, 'high': 5, 'critical': 3} · 지식깊이: {'supervision': 8, 'implementation': 1, 'intervention': 2}
- 근거:
  - [2026-04 1248pts] [vibe coded for 6 months. my codebase is a disaster.](https://www.reddit.com/r/vibecoding/comments/1su03dk/vibe_coded_for_6_months_my_codebase_is_a_disaster/)
    > 6 months of cursor and lovable and bolt.
  - [2025-09 86pts] [Anyone else tired of starting vibe coding projects that turn into complete disas](https://www.reddit.com/r/vibecoding/comments/1nq2clq/anyone_else_tired_of_starting_vibe_coding/)
    > The PRD said WHAT to build, but Cursor was constantly guessing HOW to build it, and those guesses kept changing.
  - [2025-12 120pts] [A vibe coding hallucination from Sonnet 4.5 I paid $3k for](https://www.reddit.com/r/vibecoding/comments/1piwt8t/a_vibe_coding_hallucination_from_sonnet_45_i_paid/)
    > I had asked to change a label on the pricing page about the plan’s limits.
  - [2025-10 8pts] [Vibecoding saved me from burnout, then nearly destroyed my reputation](https://www.reddit.com/r/vibecoding/comments/1o290ix/vibecoding_saved_me_from_burnout_then_nearly/)
    > Then the security audit hit.
  - [2026-05 0pts] [A real developer looked at my vibe coded app today. I need to talk about what ha](https://www.reddit.com/r/vibecoding/comments/1tk97sa/a_real_developer_looked_at_my_vibe_coded_app/)
    > first thing he finds is my API keys just chilling in the code.

## 12. dev/prod 미분리 + 백업 부재 (복합)
- 카테고리: `env_mismatch_dev_prod, data_loss_no_backup` — 개발/프로덕션 미분리 + 백업 부재 → 복구 불가
- 사고 사례 21건 · 전문가 글 언급 38건
- 심각도: {'critical': 10, 'medium': 2, 'high': 9} · 지식깊이: {'supervision': 15, 'awareness': 3, 'implementation': 2, 'intervention': 1}
- 근거:
  - [2026-02 775pts] [GPT 5.3 Codex wiped my entire F: drive with a single character escaping bug](https://www.reddit.com/r/vibecoding/comments/1r96647/gpt_53_codex_wiped_my_entire_f_drive_with_a/)
    > It deleted my project, my Docker data, everything on the drive.
  - [2025-06 0pts] [I need help!!](https://www.reddit.com/r/vibecoding/comments/1lkonod/i_need_help/)
    > When I tried implementing the backend, I ended up losing the entire project.
  - [2026-01 0pts] [Had a potential $500k ARR lifestyle app yesterday. Now all I have is frustration](https://www.reddit.com/r/vibecoding/comments/1qdk8ic/had_a_potential_500k_arr_lifestyle_app_yesterday/)
    > For every little thing I tried to fix, 5 things got broken.
  - [2026-04 0pts] [Well… I just destroyed my own project](https://www.reddit.com/r/vibecoding/comments/1svmxnl/well_i_just_destroyed_my_own_project/)
    > Then I asked a runable AI tool to clean things up a bit — just remove unused functions and double-check before deleting anything.
  - [2026-05 0pts] [An AI wiped out all my customers and I have no idea how to fix it because I can'](https://www.reddit.com/r/vibecoding/comments/1tqiehs/an_ai_wiped_out_all_my_customers_and_i_have_no/)
    > Then I asked the AI to "clean up" something in my code.
