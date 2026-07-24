"""Step 1 — 월별 JSON 파일 로드·검증·통합.

사용법:
    python 01_load_validate.py <data_dir> <output_combined.json>

<data_dir> 안의 vibecoding_*.json 파일을 전부 읽어 하나로 합칩니다.
각 파일은 게시물 dict의 리스트여야 하며, 최소한 다음 키를 가정합니다:
    id, title, selftext, score, num_comments, created_utc, permalink,
    author, link_flair_text, comments (list of {body, score, ...})

검증 항목:
  - 파일별 게시물 수와 실제 날짜 범위 (파일명과 내용 불일치 탐지)
  - 파일 간 중복 id
  - 월별 게시물 수 (볼륨 추세)
  - 본문 길이 분포 (실질 분석 대상 규모 추정)
"""
import json, sys, glob, os, datetime, collections, statistics


def main(data_dir, out_path):
    files = sorted(glob.glob(os.path.join(data_dir, '*vibecoding_*.json')))
    if not files:
        sys.exit(f"no vibecoding_*.json files found in {data_dir}")

    allposts = []
    for fn in files:
        with open(fn) as f:
            d = json.load(f)
        ts = [p['created_utc'] for p in d if p.get('created_utc')]
        lo = datetime.datetime.utcfromtimestamp(min(ts)).date()
        hi = datetime.datetime.utcfromtimestamp(max(ts)).date()
        print(f"{os.path.basename(fn):45s} {len(d):6d} posts  {lo} → {hi}")
        allposts += d

    ids = collections.Counter(p['id'] for p in allposts)
    dups = sum(1 for v in ids.values() if v > 1)
    print(f"\ntotal: {len(allposts)}   duplicate ids across files: {dups}")

    by_month = collections.Counter(
        datetime.datetime.utcfromtimestamp(p['created_utc']).strftime('%Y-%m')
        for p in allposts)
    print("posts per month:")
    for m, n in sorted(by_month.items()):
        print(f"  {m}: {n}")

    st_lens = [len(p.get('selftext') or '') for p in allposts]
    print(f"\nselftext: median len {statistics.median(st_lens):.0f}, "
          f">100 chars: {sum(1 for l in st_lens if l > 100)}, "
          f">300 chars: {sum(1 for l in st_lens if l > 300)}")

    ncom = sum(len(p.get('comments') or []) for p in allposts)
    print(f"comments captured: {ncom}")

    with open(out_path, 'w') as f:
        json.dump(allposts, f)
    print(f"\nsaved combined corpus → {out_path}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
