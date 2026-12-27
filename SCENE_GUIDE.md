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
| Fire / light | `fire_pit(cv,tv,edge_x,a,flare)` animated flames in a pit (foreground; pair with `cliff(side=-1)`) · `side_ray(cv,x_floor,a)` slanted ray of light from the upper right |
| Motion | `run(ph)` sprint cycle |
| Worries / mind | `thought_bubble(..., 'scribble', light=True)` crowded-mind bubble (moving tangle) · icons `money`/`family`/`war` + `text_image` labels · `worry_money/family/war` vignettes · `dust_storm(calm=(cx,r))` with a still zone |
| Trapped / way out | `stone_wall(..., door=)` · `door_path` (arched doorway, straight sides) · `door_light` · `tempting_door(label=)` (haram way out, warm flicker) · `wall_crack` · `bribe_hand` |
| Sins / burden | `burden_stones(cv, J, face, tv, appear, crack, gone)` dark stones on the back that follow any pose (incl. sujood), crack with light and crumble into rising teal |

New props: add them to `kit.py` in the same style (glow pass + solid pass, palette colors), and list them here.

## Custom audio & sound effects
- A scene can use its own recitation: `AUDIO_FILES = {ayah: 'audio/SSSAAA.mp3'}` (Salim supplies the file; put the reciter's name in the caption).
- `SFX = [(video_s, 'sfx/x.wav', gain)]` mixes effects (synthesized, in `sfx/`) — never music; keep them under the recitation and mostly in the lead-in.

- **Never cut an ayah in the middle (Salim, 2 Dec)** — use whole ayat. (`START_WORD`/`END_WORD`/`END_CUT` exist but don't use them for new reels.)
- Long ayat: when Alafasy's pauses don't match auto-timing, set `TIMING_OVERRIDES` from the energy profile (dips/pauses), phrase by phrase.
- `END_CTA` sets the end-card line (e.g. 'آية كل يوم… تابعنا').
- Part of an ayah: `START_WORD = {ayah: word_index}` (cuts at the quietest point of the pause before that word; start after a waqf). Cross-check the shown part.
- Ranges: `AYAH_JOIN = (tail, head)` seconds kept between ayat — Salim wants no audible gap, use ≈(0.10, 0.04).

## Workflow
```bash
python3 make_reel.py info   S:A          # words + cross-check + timings  (cross-check MUST say match)
python3 make_reel.py sheet  S:A [t ...]  # look at stills, fix, repeat
python3 make_reel.py render S:A          # → out/SSSAAA.mp4 + cover
python3 make_reel.py stage  S:A          # → reels/ + public URLs (after approval only)
python3 make_reel.py log    S:A MEDIA_ID PERMALINK
```

## Saved motions (approved — reuse, don't reinvent)
| Motion | Call | Reference |
|---|---|---|
| **Sujood** (approved by Salim, Nov 2026) | `sujood_motion(t, t_down, t_up)` → pose. Ends in kneeling du'a with hands raised; `end=STAND` to stand instead | `motions/sujood.mp4`, `motions/sujood_sheet.png` |
| Walk | `walk(tv*5.2)` + `walk_x(...)` | scenes/018028.py |
| Turn | animate `face` -1 → 1 | scenes/018028.py |
Preview any motion: `python3 tools/motion_preview.py <name>` (add new ones to `MOTIONS` there).

## Lessons learned — do NOT repeat these mistakes
**Performance (full check, 27 Dec 2026: 27 Instagram reels; replaces the 29 Nov notes)**
Small samples: treat these as leads to test, not laws. Re-check about every 10 reels.
- Baseline: median skip rate 66% (left within 3 s), median watch 6.6 s, usual reach 500–1,900. 24.8k total reel reach → 21 followers.
- Openings that held best (skip 56–60%): a visible struggle or a strange sight already happening in frame 1, drawn large: labelled stairs (29:69), burdens and a closing door (20:25-28), the sea as ink (18:109), a threatened group (3:173), a man leaving his warm bed (32:16).
- Weakest openings: a lone figure walking through a landscape (2:152 78%, 18:45 80% on only 130 reach), a small figure or a dim/black first frame (94:5-8 72%, 3:139 70%).
- Hook text alone does not save a plain opening. Curiosity questions over a strong picture got 58–60% (18:109 «ماذا لو…», 32:16 «لماذا…», 14:7 «كم نعمة…»), but «الدنيا… كم تدوم؟» over a walking figure got 80% (18:45); «متى آخر مرة…» (sounds like blame) got 73% (57:16, only 110 reach) and 78% (2:152). Don't use «متى آخر مرة…» again.
- Shares come from a named person to send it to: parents (17:23-24) 40 per 1,000 reached, the next best 9 (13:28), then 6:116 and Friday 18:46 at about 8, du'a before an exam (20:25-28) at 7.
- Length does not hurt reach. Story ayat of 38–59 s got the longest watch (3:173-174 18 s, 32:16-17 14 s, 2:286 11 s, 2:155-157 11 s). Don't pick an ayah only because it is short.
- Skip rate and watch time did not predict reach in these reels. 5 of 27 were barely shown (under 150). Four of those came within 12 h of the previous reel, none of the 10 posted 15 h+ after it. But many reels posted close together did fine (2:286 and 3:139 were 10 minutes apart, both ~1,300+), so spacing is a precaution, not a proven cause.
- End-card text is seen by few people (typical watch 6.6 s), so anything important must be in the first seconds.
- TikTok (16 reels, last posted 13 Dec): 62–135 views each, watch 1.5–5.8 s, 6 new followers from 1,408 views, a better follow rate than Instagram but tiny numbers.

**Poses & motion**
- Sujood: palms on the floor by the head, **elbows raised back off the ground**, nothing in front of the face, hips highest, forehead on the floor.
  Arms slightly thinner (`arm_w=0.75`). Always use `sujood_motion` / `to_sujood` / `from_sujood` — never snap, never rush.
  Hold sujood ≥ 1.5 s.
- Going down from / up to standing must pass through `CROUCH` (knees forward). Blending STAND ↔ kneeling directly makes the leg flick backwards.
- Ending a scene in worship: rise from sujood straight into **kneeling du'a with hands raised** (like the profile picture) — not standing.
- Repeated ayat (e.g. 94:5–6): don't play the same beat twice (down–up–down–up). Build **one long continuous** arc across both.
- Any new pose key must have a default in `POSE_DEFAULTS` (otherwise `blend` fades it from 0 — e.g. arms vanished).

- Walk/run phase must come from distance travelled (walk ≈ 0.036 rad/px, run ≈ 0.022 rad/px at scale 0.82·SC), not time — otherwise feet slide and it looks jittery.
- Keep "you" the same size as the other people; distinguish by colour/glow only.

- From kneeling into sujood: KNEEL_REST → KNEEL_UP → SUJOOD (skip the crouch, it would make him stand up first).

- Hands on the head: `ua≈120, fa≈258` (hand over the temple). Larger angles read as horns.
- Don't give every extra the same gesture — vary the poses (Salim, 48:4).

- Cause before effect, and give it time: e.g. the door opens only after the forehead is on the ground; no rushed beats (Salim, 65:2–3).
- "Trapped" must read instantly: narrow cell, low ceiling, walls closing in, pushing against them.

- Ending in du'a after sujood: `from_sujood(t, t_up)` with NO `end` — passing `end=KNEEL_DUA` makes him stand half up and drop back (glitch, 29:69).
- Walking up stairs/ledges: plant the feet with leg IK (see `ik_leg`/`climb` in scenes/029069.py), never slide a canned pose upward.
- Camera zoom (`translate/scale` in a scene): keep the sky un-zoomed (draw it before the transform) and use gradient shaders, not huge blurs, for big glows — zoomed blurs clip into hard-edged blocks.
- `glow()` FILLS: for glowing lines/open paths use `glow_stroke()`.

- Captions — ornate brackets: write the verse as `﴾…﴿` (U+FD3E first, U+FD3F last). Instagram mirrors them in RTL, so `﴿…﴾` shows reversed/opening outwards (Salim, 2 Dec). Ornate brackets

**Imagery**
- A haram temptation must be something that really offers what the person needs in that scene (a haram way *out* for someone trapped), and must be labelled clearly; never imply money/gold itself is haram.
- Doorways are arches with straight sides to the floor — never a floating capsule.
- Fire = real animated flames (`fire_pit`), not a glowing box. Guidance light = a slanted ray (`side_ray`), not a floating capsule/gate.
- Crowds that aren't "you" use a clearly different colour (e.g. blue-slate), not a near-white grey.
- Dunya / زينة = concrete things people chase: gold bars, cash, coins, a car (`dunya_pile`) — not abstract sparkles.

**Text**
- Ranges: one ayah per line, centred, with ۝ markers. Silence between ayat is trimmed automatically.
- Letter tails/kasras must never be clipped: after any text-layout change, zoom on the bottom of the text lines in a still.

**Rendering & QA (before sending any video)**
1. `sheet` stills while designing; zoom (crop) on figures at key poses and on the text bottoms.
2. After `render`, build a contact sheet across the **whole MP4** (`ffmpeg -vf fps=1/1.5,scale=140:-1,tile=14x1`) and look at it —
   a blank/early-faded second half means a render problem (once caused by workers racing on the audio file; fixed with `reuse_audio`).
3. Watermark handle is `@yatafakkaroun_`.

**Hooks & endings**
- Frame 1 must be bright and moving (3:139 opened dim and still → 70% skip). Start close on the action, no fade-in (`FADE_IN = 0`), then pull the camera back.
- Friday/Al-Kahf reels: end on a reminder panel drawn **below the floor** (y≈1440–1670), not over the figures, and set `END_CTA` to a send prompt (e.g. «أرسلها لمن تحب… ليقرأ الكهف اليوم»).
- English meaning (Dec 2026): the engine shows Saheeh International under the Arabic, one ayah at a time (`EN = False` in a scene turns it off). Leave the area just below the text clear of key action.
- World change (Dec 2026): `dawn_sky(cv, tv, u)` + `hills(cv, u)` + `near_slopes(cv, u)` + `garden(...)` + `round_tree(...)` give a whole-world shift (night/storm → dawn garden) from one value u. Use it at the verse's turning word, not just a single light beam.
- Joins between ayat (Dec 2026): the end of an ayah is found from the file's own silence, not from a loudness ratio. Afasy often holds the last madd for ~2 s at an even level (3:173 «ٱلْوَكِيلُ»); the old detector cut it off and the next ayah jumped in. Always listen/check the join energy after rendering a range.
- Posting (Dec 2026): if a post call is interrupted, assume it may have gone through. Windsor's media list can be ~7 min stale (check `cache_age`), so wait and re-check before posting again. Never post the same video twice: Instagram buries the second copy (3:173-174 copy 2 got 48 reach).
- English layout (Dec 2026, Salim: "cramped"): the meaning is shown as subtitles below the floor line (EN_Y≈1585), in chunks of ≤ 2 lines split at clause ends or before joining words, timed through the ayah. Keep the area just below the floor free of key action while the ayah plays; end-card panels come after the recitation.
- Hook (Dec 2026): a short question on screen for the first ~2 s (UI font, not the Mushaf font), and only on top of a strong picture. Use a curiosity question («ماذا لو صار البحر كلّه حبرًا؟»), not a blaming one («متى آخر مرة…», see Performance).
- Captions (Dec 2026): Instagram allows at most 5 hashtags — brand, surah, topic, #تدبر_القرآن, #quran.
- Don't join an ayah reel and a poem/nasheed into one video (Salim, 8 Dec): the end of the ayah reads as the end of the reel and viewers scroll away. Post them as separate reels (`tools/poem_reel.py` renders a poem reel; `FADE_OUT` in a scene turns off the fade to black).
- Poem reels: under each verse, a small box with the word meaning or the hadith/ayah it alludes to, with the reference (Salim liked this).
- Friday (Jum'ah) reels (Salim, Dec 2026): the "read Surat Al-Kahf today" reminder must be visible even if the viewer scrolls after a few seconds — make the hook itself the reminder («اليوم الجمعة… هل قرأت سورة الكهف؟», frame 1), then keep a small pill «اليوم الجمعة • لا تنسَ قراءة سورة الكهف» on screen (y≈1448–1512, above the English subtitles) until the end Jum'ah card replaces it. See scenes/018046.py foreground().
