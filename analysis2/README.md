# r/vibecoding 코퍼스 인사이트 분석 — 재현 패키지

2025-06 ~ 2026-06 (13개월, 64,855개 게시물) r/vibecoding 덤프에서
AAAI-27 논문용 인사이트를 뽑을 때 실제로 사용한 워크플로우와 코드입니다.

## 실제 진행된 워크플로우

이번 분석에는 **LLM 라벨링이 사용되지 않았습니다.** 전 과정은 아래 두 축입니다:

1. **정량 (Python, 이 패키지의 scripts/)** — 정규식·카운팅 기반. 통계라기보다
   "어디를 읽어야 하는지"를 찾는 발견(discovery) 도구.
2. **질적 (사람이 직접 읽기)** — 스크립트가 추린 후보 글의 본문·상위 댓글을
   읽고, 논문 분류체계와의 대응·인용구·벤치마크 시나리오 재료를 수집.

단계별로는:

```
[1] 01_load_validate.py   파일 로드 → 날짜 범위·중복 id·월별 볼륨·본문 길이 검증
                          → 통합 corpus JSON 생성
[2] 02_theme_trends.py    11개 실패 테마의 월별 비율 (시간 안정성 확인)
                          + 사고 서사(incident) 후보 추출 (~2,600건)
[3] 03_find_key_posts.py  읽을 후보 발굴: incident(engagement순) / 전문가 리뷰 /
                          "what must I know" 질문 / 월별 top(밈 편향 확인) /
                          품질 점검(재게시·홍보 계정·게시물 유형 분포)
[4] 04_read_posts.py      후보를 하나씩 열람 (본문 + 점수 상위 댓글)
                          ← 여기서부터는 사람의 질적 판단
[5] (사람) 종합           테마 안정성 + 전문가 수렴 + 대표 사례 → 인사이트 문서 작성
```

핵심 설계 판단 두 가지:
- **점수 기반 샘플링을 버림.** 상위권은 밈·이벤트가 지배하고 핵심 전문가 글은
  저점수에 묻혀 있어서, 내용 패턴(정규식) 기반으로 후보를 뽑고 engagement로
  정렬만 했습니다.
- **댓글을 분석 대상에 포함.** OP를 교정하는 전문가 진단이 댓글에 있는 경우가
  많아, 열람 시 항상 상위 댓글을 함께 봤습니다.

## 사용법

```bash
# 1. 통합 + 검증  (data/raw/ 안에 vibecoding_YYYYMM*.json 배치)
python scripts/01_load_validate.py data/ combined.json

# 2. 월별 테마 추세 + 사고 후보 저장
python scripts/02_theme_trends.py combined.json incidents.json

# 3. 읽을 후보 발굴 (모드별 실행 가능)
python scripts/03_find_key_posts.py combined.json                # 전부
python scripts/03_find_key_posts.py combined.json --mode experts # 전문가 글만

# 4. 개별 글 열람
python scripts/04_read_posts.py combined.json --title "codebase is a disaster"
python scripts/04_read_posts.py combined.json --id 1su03dk --chars 2500 --comments 5
```

의존성: Python 3.8+ 표준 라이브러리만 사용 (설치 불필요).

## 데이터 형식 가정

각 JSON 파일은 게시물 dict의 리스트:

```json
{"id": "...", "title": "...", "selftext": "...", "score": 0,
 "num_comments": 0, "created_utc": 0, "permalink": "...", "author": "...",
 "link_flair_text": null, "comments": [{"body": "...", "score": 0}]}
```

## 한계 (그대로 논문에 쓰면 안 되는 것)

- 정규식 테마 매칭은 recall 지향 발견 도구입니다. 밈·홍보가 섞이므로
  **비율 수치는 경향 파악용**이며, 논문의 정식 분류는 LLM 라벨링 +
  전문가 샘플 검증(`prompts/labeling_prompt.md`)을 거쳐야 합니다.
- 게시물 유형 분포(밈 38% 등)는 거친 휴리스틱 추정치입니다.
- Reddit은 자기선택 표본이므로 모집단 비율 추정("비개발자의 X%가...")에
  사용하면 안 됩니다 (발견·분류·시나리오 설계용).

## prompts/

`labeling_prompt.md` — 이번 분석에는 사용하지 않았지만, 분석 결과를 반영해
설계한 다음 단계(정식 taxonomy 코딩)용 3단계 LLM 라벨링 프롬프트 제안:
Stage 1 게시물 유형 필터 → Stage 2 INCIDENT 상세 코딩(위임 작업, 무요청 변경,
증상, 원인, 누락 지식, 지식 깊이 4단계) → Stage 3 전문가 글 결함 추출.
프롬프트 말미에 이번 분석에서 확인된 함정 5가지(점수 샘플링 금지, 댓글 포함,
dedupe 선행, 자기식별 의존 금지, 모델 계열 분리)를 정리해 두었습니다.
