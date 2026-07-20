# msk — r/vibecoding 수집·분석 파이프라인

Reddit r/vibecoding 서브레딧 게시물을 **인증 없이** 수집하고, **통계 + LLM**으로
분석한 뒤 **CSV 데이터와 마크다운 리포트**를 생성하는 파이프라인.

## 흐름

```
수집(fetch) → 저장(raw JSON) → 통계(pandas) → LLM(LangChain/LangGraph) → 리포트(md) + CSV
```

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

## LLM 분석 (LangChain + LangGraph)

모든 LLM 호출은 LangChain을 거치며, 다단계 분석은 LangGraph 상태 그래프로 실행:
`chunk → analyze_chunks(주제·페인포인트·감성 추출) → synthesize(종합)`.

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
# 최신 게시물 100개를 GPT로 분석 (기본)
uv run python main.py --source arctic --limit 100 --gpt

# Claude로 분석
uv run python main.py --source arctic --limit 100 --claude

# 특정 기간만 수집
uv run python main.py --source arctic --limit 500 --after 2025-01-01 --before 2025-06-30

# 키워드 필터 / 오래된 것부터
uv run python main.py --source arctic --limit 200 --query cursor
uv run python main.py --source arctic --limit 200 --oldest-first

# 재수집 없이 캐시로 재분석 / LLM 없이 통계만
uv run python main.py --from-cache --no-llm
```

## 출력

- `data/raw/vibecoding_<source>_<sort>_<count>.json` — 정규화된 원본 게시물
- `data/processed/*.csv` — 통계 테이블(요약, 상위 게시물, 플레어, 시간대, 키워드)
- `data/processed/report.md` — 통계 + LLM 종합 리포트

`data/`와 `.env`는 `.gitignore`에 포함되어 커밋되지 않는다.

## 참고: 네트워크

- Reddit 공개 JSON(`--source json`)은 현재 대부분의 네트워크에서 403 HTML 차단
  페이지를 반환한다. User-Agent를 바꿔도 우회되지 않으므로 `--source arctic`을 쓴다.
- Arctic Shift는 rate limit이 빡빡하다. 대량 수집 시 HTTP 422가 잦으면
  `src/msk/config.py`의 `REQUEST_DELAY`를 올린다.
- 네트워크 없이 파이프라인 로직만 검증하려면 `--from-cache --no-llm`.

## 구조

```
src/msk/
  config.py            # .env 로딩, 상수, 프로바이더 키 검증
  fetch/               # json / arctic 어댑터 + 공통 스키마 정규화
  storage.py           # raw JSON 저장·로딩 (캐시)
  analyze_stats.py     # pandas 정량 분석
  llm/                 # 프로바이더 팩토리 + LangGraph 그래프 + Pydantic 스키마
  report.py            # 마크다운 리포트 생성
main.py                # CLI 오케스트레이션
```
