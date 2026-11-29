#!/usr/bin/env python3
"""لعلّهم يتفكّرون — reel pipeline CLI.

  (a range like 94:5-8 makes one reel of consecutive ayat)
  python3 make_reel.py info   18:28            verse words, text cross-check, word timings
  python3 make_reel.py sheet  18:28 [t ...]     contact sheet of stills (default: 8 evenly spaced) → out/SSSAAA_sheet.png
  python3 make_reel.py render 18:28             full video → out/SSSAAA.mp4 + out/SSSAAA_cover.jpg
  python3 make_reel.py stage  18:28             copy video + cover into reels/ for GitHub Pages, print public URLs
  python3 make_reel.py log    18:28 MEDIA_ID PERMALINK    record a published post in posted.json
"""
import json, os, shutil, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reelkit import quran, timing

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGES = 'https://shm025.github.io/yatafakkaroun-media'

def ref(x):
    s, a = x.split(':'); a, a2 = (a.split('-') + [None])[:2]
    return int(s), int(a), (int(a2) if a2 else None)

def main():
    cmd, (s, a, a2) = sys.argv[1], ref(sys.argv[2])
    tag = quran.tag(s, a, a2)
    out = os.path.join(ROOT, 'out')
    if cmd == 'info':
        for ay in range(a, (a2 or a) + 1):
            print(quran.label(s, ay), '| cross-check:', quran.cross_check(s, ay))
        from reelkit.engine import Reel
        r = Reel(s, a, a2)
        for i, (t, x) in enumerate(zip(r.T, r.words)): print(f'{i:3d} {t:6.2f}  {x}')
        print(f'audio {r.dur:.2f}s  video {r.total:.2f}s'); return
    if cmd == 'log':
        path = os.path.join(ROOT, 'posted.json')
        log = json.load(open(path)) if os.path.exists(path) else []
        log.append(dict(verse=sys.argv[2], label=quran.label(s, a, a2), media_id=sys.argv[3], permalink=sys.argv[4],
                        posted=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')))
        json.dump(log, open(path, 'w'), ensure_ascii=False, indent=1); print('logged'); return
    if cmd == 'stage':
        os.makedirs(os.path.join(ROOT, 'reels'), exist_ok=True)
        shutil.copy(f'{out}/{tag}.mp4', f'{ROOT}/reels/{tag}.mp4')
        shutil.copy(f'{out}/{tag}_cover.jpg', f'{ROOT}/reels/{tag}_cover.jpg')
        print(f'{PAGES}/reels/{tag}.mp4'); print(f'{PAGES}/reels/{tag}_cover.jpg'); return
    from reelkit.engine import Reel
    r = Reel(s, a, a2)
    os.makedirs(out, exist_ok=True)
    if cmd == 'sheet':
        ts = [float(x) for x in sys.argv[3:]] or [r.total*(i+0.5)/8 for i in range(8)]
        r.contact_sheet(ts, f'{out}/{tag}_sheet.png'); print(f'{out}/{tag}_sheet.png', [round(t, 1) for t in ts])
    elif cmd == 'render':
        v, c = r.render(out); print(v); print(c)

if __name__ == '__main__':
    main()
