#!/usr/bin/env python3
"""لعلّهم يتفكّرون — reel pipeline CLI.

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
    s, a = x.split(':'); return int(s), int(a)

def main():
    cmd, (s, a) = sys.argv[1], ref(sys.argv[2])
    tag = f'{s:03d}{a:03d}'
    out = os.path.join(ROOT, 'out')
    if cmd == 'info':
        w = quran.words(s, a)
        print(quran.label(s, a), '|', len(w), 'words'); print('cross-check:', quran.cross_check(s, a))
        st, d = timing.word_starts(w, quran.audio(s, a))
        for i, (t, x) in enumerate(zip(st, w)): print(f'{i:3d} {t:6.2f}  {x}')
        print(f'audio {d:.2f}s'); return
    if cmd == 'log':
        path = os.path.join(ROOT, 'posted.json')
        log = json.load(open(path)) if os.path.exists(path) else []
        log.append(dict(verse=f'{s}:{a}', label=quran.label(s, a), media_id=sys.argv[3], permalink=sys.argv[4],
                        posted=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')))
        json.dump(log, open(path, 'w'), ensure_ascii=False, indent=1); print('logged'); return
    if cmd == 'stage':
        os.makedirs(os.path.join(ROOT, 'reels'), exist_ok=True)
        shutil.copy(f'{out}/{tag}.mp4', f'{ROOT}/reels/{tag}.mp4')
        shutil.copy(f'{out}/{tag}_cover.jpg', f'{ROOT}/reels/{tag}_cover.jpg')
        print(f'{PAGES}/reels/{tag}.mp4'); print(f'{PAGES}/reels/{tag}_cover.jpg'); return
    from reelkit.engine import Reel
    r = Reel(s, a)
    os.makedirs(out, exist_ok=True)
    if cmd == 'sheet':
        ts = [float(x) for x in sys.argv[3:]] or [r.total*(i+0.5)/8 for i in range(8)]
        r.contact_sheet(ts, f'{out}/{tag}_sheet.png'); print(f'{out}/{tag}_sheet.png', [round(t, 1) for t in ts])
    elif cmd == 'render':
        v, c = r.render(out); print(v); print(c)

if __name__ == '__main__':
    main()
