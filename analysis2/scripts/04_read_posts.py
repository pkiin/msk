"""Step 4 — 게시물 본문·상위 댓글 열람 (질적 검토용).

사용법:
    python 04_read_posts.py <combined.json> --title "codebase is a disaster"
    python 04_read_posts.py <combined.json> --id 1su03dk
    python 04_read_posts.py <combined.json> --title "RLS" --chars 2000 --comments 5

제목 부분 문자열(대소문자 무시) 또는 id로 게시물을 찾아
본문 앞부분과 점수 상위 댓글을 출력한다.
실제 분석에서는 03에서 뽑힌 후보 목록을 이 스크립트로 하나씩 읽으며
논문 분류체계와의 대응, 인용구, 벤치마크 시나리오 재료를 수집했다.
"""
import json, sys, datetime, argparse


def show(p, chars=1400, ncom=3):
    m = datetime.datetime.utcfromtimestamp(p['created_utc']).strftime('%Y-%m-%d')
    print('=' * 100)
    print(f"[{m}] [{p['score']}pts, {p['num_comments']}com] {p['title']}")
    pl = str(p.get('permalink') or '')
    print((pl if pl.startswith('http') else 'https://reddit.com' + pl) + '\n')
    print((p.get('selftext') or '')[:chars])
    coms = sorted(p.get('comments') or [], key=lambda c: -(c.get('score') or 0))[:ncom]
    for c in coms:
        body = (c.get('body') or '').replace('\n', ' ')[:300]
        print(f"  >> ({c.get('score')}) {body}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('corpus')
    ap.add_argument('--title', help='substring of title (case-insensitive)')
    ap.add_argument('--id', help='exact post id')
    ap.add_argument('--chars', type=int, default=1400)
    ap.add_argument('--comments', type=int, default=3)
    ap.add_argument('--max', type=int, default=5, help='max matches to show')
    a = ap.parse_args()

    with open(a.corpus) as f:
        posts = json.load(f)

    shown = 0
    for p in posts:
        if a.id and p['id'] == a.id:
            show(p, a.chars, a.comments); shown += 1; break
        if a.title and a.title.lower() in (p['title'] or '').lower():
            show(p, a.chars, a.comments); shown += 1
            if shown >= a.max:
                break
    if not shown:
        print('no match')


if __name__ == '__main__':
    main()
