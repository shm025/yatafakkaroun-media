# yatafakkaroun-media — لعلّهم يتفكّرون

Animated Quran reels for Instagram **@yatafakkaroun_**: an ayah, Mishary Alafasy's recitation, the text revealed word by word,
and a short visual allegory of its meaning.

| Path | What |
|---|---|
| `make_reel.py` | CLI: info / sheet / render / stage / log |
| `reelkit/` | engine (text, timing, rendering), animation kit, verse + audio fetchers |
| `scenes/SSSAAA.py` | one scene per ayah — see `SCENE_GUIDE.md` |
| `captions/SSSAAA.txt` | the Instagram caption for that reel |
| `reels/` | published videos + covers, served by GitHub Pages for Instagram to fetch |
| `posted.json` | log of published reels |
| `fonts/` | Amiri Quran, Tajawal (SIL OFL) |

Sources: verse text — Tanzil Uthmani via `semarketir/quranjson`, cross-checked against KFGQPC Hafs (`fawazahmed0/quran-api`);
audio — `QuranHub/quran-audio-hafs-alafasy` (public domain, md5-verified).

Setup: `pip install skia-python pillow numpy` and `ffmpeg`.
