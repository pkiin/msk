"""LLM 라벨링 파이프라인 공통 모듈 (OpenRouter, 표준 라이브러리만 사용).

- .env(analysis2의 상위 = repo 루트) 로드: OPENROUTER_API_KEY / OPENROUTER_MODEL
- OpenRouter chat/completions 호출 (urllib), JSON 응답 파싱(코드펜스 방어)
- 재실행 가능한 캐시(jsonl): (post id 기준) 이미 라벨한 글은 건너뜀 → 중단/재개 가능
- 스레드 동시 호출 + 재시도(지수 백오프)

의존성 없음. 05/06/07/08 스크립트가 공유한다.
"""
import json, os, sys, time, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def repo_root():
    # analysis2/scripts/llm_common.py → repo 루트는 상위 2단계
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(here, "..", ".."))


def load_env(path=None):
    """.env를 파싱해 os.environ에 없는 키만 채운다 (기존 환경변수 우선)."""
    path = path or os.path.join(repo_root(), ".env")
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            os.environ.setdefault(k, v)


def get_config(model_override=None):
    load_env()
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("OPENROUTER_API_KEY not found (.env at repo root)")
    model = model_override or os.environ.get("OPENROUTER_MODEL") or "openai/gpt-5.4-mini"
    return key, model


def _strip_json(txt):
    """모델이 코드펜스/설명을 붙여도 JSON 본문만 뽑아낸다."""
    t = txt.strip()
    if t.startswith("```"):
        t = t.split("```", 2)[1] if t.count("```") >= 2 else t.strip("`")
        if t.lstrip().lower().startswith("json"):
            t = t.lstrip()[4:]
    t = t.strip()
    # 첫 { 또는 [ 부터 마지막 } 또는 ] 까지
    starts = [i for i in (t.find("{"), t.find("[")) if i != -1]
    if starts:
        s = min(starts)
        e = max(t.rfind("}"), t.rfind("]"))
        if e > s:
            t = t[s:e + 1]
    return t


def call_llm(key, model, system, user, temperature=None, max_retries=4, timeout=120,
             force_json=True):
    """OpenRouter 1회 호출 → 파싱된 JSON(dict/list) 반환. 실패 시 예외."""
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    if temperature is not None:
        body["temperature"] = temperature
    if force_json:
        body["response_format"] = {"type": "json_object"}

    data = json.dumps(body).encode()
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "X-Title": "vibecoding-labeling",
    }
    last = None
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(OPENROUTER_URL, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                resp = json.loads(r.read().decode())
            content = resp["choices"][0]["message"]["content"]
            return json.loads(_strip_json(content))
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode()[:300]}"
            # response_format 미지원 모델이면 끄고 재시도
            if e.code == 400 and force_json:
                body.pop("response_format", None)
                data = json.dumps(body).encode()
                force_json = False
                continue
            if e.code in (429, 500, 502, 503, 529):
                time.sleep(2 ** attempt)
                continue
            break
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(2 ** attempt)
    raise RuntimeError(f"LLM call failed after {max_retries} tries: {last}")


class Cache:
    """post id → 라벨 결과. jsonl에 append하며 재실행 시 로드."""
    def __init__(self, path):
        self.path = path
        self.d = {}
        self.lock = threading.Lock()
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    self.d[rec["id"]] = rec
        print(f"cache: {len(self.d)} already labeled → {path}")

    def has(self, pid):
        return pid in self.d

    def put(self, rec):
        with self.lock:
            self.d[rec["id"]] = rec
            with open(self.path, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def values(self):
        return list(self.d.values())


def top_comments(post, n=5, chars=400):
    coms = sorted(post.get("comments") or [], key=lambda c: -(c.get("score") or 0))[:n]
    return "\n".join(f"({c.get('score')}) {(c.get('body') or '')[:chars]}" for c in coms)


def run_labeling(posts, cache, build_messages, parse_record, key, model,
                 temperature=None, workers=6, limit=None):
    """posts 각 글에 대해 LLM 호출 → cache에 저장. 재실행 시 이미 된 건 건너뜀.

    build_messages(post) -> (system, user)
    parse_record(post, raw_json) -> dict  (반드시 'id' 포함)
    """
    todo = [p for p in posts if not cache.has(p["id"])]
    if limit:
        todo = todo[:limit]
    print(f"to label: {len(todo)} (skipping {len(posts) - len(todo)} cached/over-limit), "
          f"model={model}, workers={workers}")
    done = [0]
    errs = [0]

    def work(p):
        system, user = build_messages(p)
        try:
            raw = call_llm(key, model, system, user, temperature=temperature)
            rec = parse_record(p, raw)
            cache.put(rec)
        except Exception as e:
            errs[0] += 1
            rec = parse_record(p, {"_error": str(e)})
            cache.put(rec)
        done[0] += 1
        if done[0] % 20 == 0 or done[0] == len(todo):
            print(f"  {done[0]}/{len(todo)} (errors {errs[0]})")

    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(as_completed(ex.submit(work, p) for p in todo))
    print(f"done. total cached now: {len(cache.d)}, errors this run: {errs[0]}")
