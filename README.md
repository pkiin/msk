# msk — r/vibecoding 수집·분석 파이프라인

Reddit r/vibecoding 서브레딧 게시물을 **인증 없이** 수집하고, **통계 + LLM**으로
분석한 뒤 **CSV 데이터와 마크다운 리포트**를 생성하는 파이프라인.

## 흐름

```
수집(fetch) → 저장(raw JSON) → 통계(pandas) → LLM(LangChain/LangGraph) → 리포트(md) + CSV
```

## 서브커맨드 (수집/분석 분리)

LLM 요금이 나가기 전에 **몇 건 모이는지·비용이 얼마인지 먼저 확인**할 수 있도록
단계를 나눴다.

| 커맨드 | 하는 일 | 요금 |
|--------|---------|------|
| `fetch` | 스레드(+댓글) 수집 → raw JSON 저장 → **비용 미리보기** 출력 | 무료 |
| `analyze` | 저장된 raw JSON 로드 → 통계 + 2-pass 주석 → 5종 파일 | **유료** (확인 프롬프트 있음) |
| `run` | fetch + analyze 한 번에 | 유료 |

```bash
# 1) 최근 일주일치가 몇 건인지·비용이 얼마일지만 확인 (무료)
uv run python main.py fetch --last-week --limit 100

# 볼륨만 빠르게 세기 (댓글 없이 → 훨씬 빠름)
uv run python main.py fetch --last-week --limit 1000 --no-comments

# 2) 캐시된 데이터로 분석 (실행 전 비용 추정 + y/N 확인)
uv run python main.py analyze --gpt          # 확인 후 진행
uv run python main.py analyze --gpt --yes     # 확인 생략
uv run python main.py analyze --no-llm        # 통계만, 무료
```

기간 지정: `--last-week`(최근 7일), `--days N`(최근 N일), 또는
`--after`/`--before`(ISO 날짜·epoch). 앞의 둘은 `--after`를 자동 계산한다.

> **주의 — 볼륨이 크다.** r/vibecoding은 매우 활발해서 최근 기준 **주당 2000건+**
> 나온다. `--limit`으로 반드시 상한을 두고, 먼저 `fetch`로 규모와 비용을 확인한 뒤
> `analyze`를 돌리는 것을 권장한다. 비용 추정 단가는 `config.PRICING`에서 수정한다.

## 수집 소스 (둘 다 인증 불필요)

- **`--source arctic` (권장·기본 동작 확인됨)** —
  [Arctic Shift](https://arctic-shift.photon-reddit.com) 아카이브.
  기본은 **최신순**이며 `--oldest-first`로 과거부터 순회. 날짜 범위(`--after`/`--before`)와
  키워드(`--query`) 지원. 서버가 공격적으로 rate limit을 걸어 HTTP 422
  (`"Timeout. Maybe slow down a bit"`)를 반환하므로 백오프 재시도가 내장돼 있다.
- `--source json` — Reddit 공개 JSON 엔드포인트.
  **주의: 현재 다수 네트워크에서 동작하지 않음.** Reddit이 User-Agent와 무관하게
  JSON 대신 HTML 봇 차단 페이지(403)를 반환한다 (`www`/`old` 양쪽 모두 확인).
  이 경로가 막히면 `--source arctic`을 사용한다.

## LLM 분석 — 2-pass 인시던트 주석 (LangChain + LangGraph)

비프로그래머의 AI 코딩 도구 사용에서 발생한 **위임–실패–복구 시퀀스**를
증거 기반으로 주석한다. LangGraph 그래프: `extract(1차) → analyze(2차)`.

- **1차 (증거 추출)** — 해석 금지, 관찰 가능한 증거만. 스레드당 1콜.
  작성자가 명시 확인하지 않은 근본원인은 추론하지 않고, 댓글 조언은
  작성자가 해결을 확인하기 전까지 `community_hypothesis`로만 기록한다.
  인시던트는 OP뿐 아니라 **댓글에서도** 뽑는다 — 댓글 작성자가 본인의
  위임–실패–복구 사례를 이야기하면 인시던트로 추출하고(회고·토론 스레드는
  본문보다 댓글에 실제 사건이 있는 경우가 많다), 증거는 보고한 주체에 귀속시킨다.
  위임–실패–복구 시퀀스가 없는 스레드는 빈 incidents로 반환.
- **2차 (분석)** — 1차가 만든 Incident Card만 입력으로 받는다(원문 미열람).
  없던 사건을 추가할 수 없게 하려는 의도적 격리. 인시던트당 1콜.
  실패 메커니즘·위임 메커니즘·감독 주체성 붕괴·지식 격차·최소 감독 지식·
  개입 시점·리스크 6개 차원(0–3)을 산출.

두 패스 모두 `.batch()`로 동시 실행된다 (`config.LLM_CONCURRENCY`, 기본 6).

**댓글이 필수다.** 1차 규칙상 "작성자 확인"과 "커뮤니티 가설"을 구분하려면
댓글이 있어야 하므로, LLM 실행 시 스레드별 댓글을 함께 수집한다
(`--no-comments`로 끌 수 있으나 근본원인 판정 품질이 떨어진다).

프로바이더는 플래그로 선택하며, 둘은 동시에 쓸 수 없다:

| 플래그 | 프로바이더 | 필요한 `.env` 키 |
|--------|-----------|-----------------|
| `--gpt` / `-gpt` (기본) | OpenAI | `OPENAI_API_KEY` |
| `--claude` / `-claude` | Anthropic | `ANTHROPIC_API_KEY` |

`--provider openai|anthropic` 형태도 동일하게 동작한다.
선택한 프로바이더의 키가 없으면 실행 즉시 명확한 에러가 난다.

기본 모델은 `src/msk/config.py`의 `DEFAULT_MODELS`에서 설정하며 `--model`로 덮어쓴다.

## 설정

```bash
uv sync                 # 의존성 설치
cp .env.example .env    # 사용할 프로바이더의 키 입력
```

## 사용 예시

```bash
# 댓글이 쌓인 과거 스레드를 수집 → GPT로 주석 (권장)
uv run python main.py fetch --limit 100 --before 2025-06-01
uv run python main.py analyze --gpt

# 한 번에 (fetch + analyze)
uv run python main.py run --limit 100 --before 2025-06-01 --claude

# 특정 기간만 수집
uv run python main.py fetch --limit 500 --after 2025-01-01 --before 2025-06-30

# 키워드 필터 / 오래된 것부터
uv run python main.py fetch --limit 200 --query cursor
uv run python main.py fetch --limit 200 --oldest-first

# 캐시로 통계만 재생성 (무료)
uv run python main.py analyze --no-llm
```

## 출력

원본·통계:
- `data/raw/vibecoding_<source>_<sort>_<count>.json` — 정규화된 원본(+댓글)
- `data/processed/{summary,top_by_*,flair_distribution,time_patterns,keyword_frequency}.csv`
- `data/processed/report.md` — 통계 + 인시던트 주석 요약

인시던트 주석 5종:

| 파일 | 단위 | 내용 |
|------|------|------|
| `threads.csv` | 스레드 | 요약, 작성자 숙련도, 프로젝트 맥락, 인시던트 수 |
| `incidents.csv` | 인시던트 | 분석용 메인 테이블 (30개 열) |
| `evidence.jsonl` | 인시던트 | 원문 인용 스팬·타임라인·미해결 질문 (감사 추적용) |
| `oversight_concepts.csv` | 감독 개념 | 인지 단서, 검증 행동, 안전한 첫 행동, 에스컬레이션 조건 |
| `benchmark_cases.jsonl` | 인시던트 | Card + 분석 전체 (벤치마크용) |

`evidence.jsonl`은 **해석을 섞지 않고 인용만** 담아, 모든 주장을 원문으로
역추적할 수 있게 분리해 둔 파일이다. CSV의 다중값 열은 ` | `로 구분된다.

`data/`와 `.env`는 `.gitignore`에 포함되어 커밋되지 않는다.

## 참고: 네트워크

- Reddit 공개 JSON(`--source json`)은 현재 대부분의 네트워크에서 403 HTML 차단
  페이지를 반환한다. User-Agent를 바꿔도 우회되지 않으므로 `--source arctic`을 쓴다.
- Arctic Shift는 rate limit이 빡빡하다. 대량 수집 시 HTTP 422가 잦으면
  `src/msk/config.py`의 `REQUEST_DELAY`를 올린다.
- **댓글 아카이브는 게시물보다 지연된다.** 당일~최근 스레드는 댓글이 0건으로
  오는 경우가 많다. 인시던트 주석에는 `--before`로 어느 정도 지난
  (댓글이 쌓인) 구간을 지정하는 편이 결과가 좋다.
- 네트워크 없이 파이프라인 로직만 검증하려면 `analyze --no-llm`.

## 구조

```
src/msk/
  config.py            # .env 로딩, 상수, 프로바이더 키 검증
  fetch/               # json / arctic 어댑터 + 공통 스키마 정규화
  storage.py           # raw JSON 저장·로딩 (캐시)
  analyze_stats.py     # pandas 정량 분석
  llm/                 # 프로바이더 팩토리 + LangGraph 그래프 + Pydantic 스키마
  estimate.py          # 토큰 계산 + 비용 추정 (tiktoken)
  export.py            # 인시던트 주석 5종 파일(threads/incidents/evidence/oversight/benchmark) 출력
  report.py            # 마크다운 리포트 생성
main.py                # CLI (fetch / analyze / run 서브커맨드)
```
