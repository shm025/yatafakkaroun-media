# Scene guide — لعلّهم يتفكّرون

A scene is one file: `scenes/SSSAAA.py` (e.g. `scenes/018028.py` for Al-Kahf 18:28).
Read `scenes/018028.py` (long verse, several actors) and `scenes/094005.py` (short verse) as references.

## Rules for meaning (non-negotiable)
- The scene must follow the verse's established meaning (tafsir: Ibn Kathir / al-Sa'di / al-Muyassar). Don't invent interpretations.
- **Never depict** Allah, prophets, angels, or the Prophet ﷺ — not even as a stick figure. When a verse addresses the Prophet ﷺ,
  the white figure is "you", the viewer, taking the lesson.
- No music. No faces. No graphic punishment — show consequence with metaphor (falling, scattering, darkness), not gore.
- Keep it calm: night-blue world, teal light = iman/guidance/remembrance, gold = dunya, grey = heedlessness, warm flicker = desire.

## File layout
```python
"""Surah a:b — first words …
Concept: one paragraph.
Words: 0 … 1 … (index → word, so timings can be referenced)
"""
import math
from reelkit.kit import *

TIMING_OVERRIDES = {}     # {word_index: audio_seconds} — only if auto-timing is visibly wrong
# LEAD_IN = 1.6           # optional seconds before the recitation starts (default: 1.6 if verse < 8 s, else 0.6)
# TAIL = 3.6              # optional seconds after it ends (label + CTA show here)

def background(cv, k):    # optional — default is sky() + stars() + floor_line()
    ...
def actors(cv, k):        # required — everything that should reflect in the floor
    ...
def foreground(cv, k):    # optional — drawn after actors, no reflection
    ...
```
`k.ta` = seconds since recitation started (negative during lead-in) · `k.tv` = video seconds ·
`k.T[i]` = start of word i (audio seconds) · `k.END` = recitation length · `k.words`.
**Always time events with `k.T[i]`**, never hard-coded seconds, so the scene stays in sync with the recitation.

## Stage
1080×1920. Floor at y=1400 (reflected). Verse text occupies y≈150–900 → keep actors in y 900–1400.
Comfortable x range 80–1000. Figures are ~300 px tall standing (scale `SC`).

## Kit (reelkit/kit.py)
| Kind | Functions |
|---|---|
| Timing | `seg(t,a,b)` 0→1 ease · `window(t,a,b)` on with fades · `lerp` · `clamp` · `walk_x(t,t0,t1,x0,x1)` |
| Figure | `figure(cv, x, pose, face, col, a, s, y, tilt, heart, heart_a, blindfold)` · `fig_joints` + `draw_fig` · `dissolve(cv, J, q)` |
| Poses | `STAND KNEEL_DUA KNEEL_REST KNEEL_UP KNEEL_SAD HALF RUKU SUJOOD SIT HANDS_UP REACH SLUMP` · `to_sujood(t,t0,dur)` / `from_sujood(t,t0,dur,end)` (always use these — never snap into sujood) · `walk(phase)` · `beckon(tv)` · `blend(p,q,u)` |
| Turning | animate `face` from -1 to 1 — the figure squashes through 0 like a 3-D turn |
| Falling | animate `y` (+ drops) and `tilt` (degrees) |
| Colors | `P['main']` you · `P['group']` people · `P['heed']` heedless · `P['teal']` light · `P['gold']` dunya · `P['desire']` · `P['danger']` |
| Hearts | `heart='light'` (teal, `heart_a` brightness) · `heart='hollow'` (dark, empty) |
| Sky | `sky(cv, horizon)` · `stars` · `sun(cv,u)` · `moon` · `day_cycle_horizon(u)` · `floor_line` |
| Guidance | `light_beam` · `light_orb` · `light_gate` (doorway) · `path_light` (straight path) · `rising_light` · `aura` |
| Hardship | `rain` · `dark_cloud` · `cliff(cv, edge_x)` (floor ends, abyss) |
| Dunya | `dunya_pile(cv,tv,a,cx,pull,car_on)` · `gold_bar` · `banknote` · `coin` · `car` · `sparkles` |
| Misguidance | `desire_wisp` (hawa) · `flag` (false banner) · `blindfold=` on figures |

New props: add them to `kit.py` in the same style (glow pass + solid pass, palette colors), and list them here.

## Workflow
```bash
python3 make_reel.py info   S:A          # words + cross-check + timings  (cross-check MUST say match)
python3 make_reel.py sheet  S:A [t ...]  # look at stills, fix, repeat
python3 make_reel.py render S:A          # → out/SSSAAA.mp4 + cover
python3 make_reel.py stage  S:A          # → reels/ + public URLs (after approval only)
python3 make_reel.py log    S:A MEDIA_ID PERMALINK
```
