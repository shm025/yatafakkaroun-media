#!/usr/bin/env python3
"""Poem section for a combined reel: verses 43–49 of Abu Ishaq al-Ilbiri's تائية (on the dunya), voice: Salem al-Anzi.
Drawn with reelkit in the channel style. Not Quran text, so it uses Amiri (not the Mushaf font).

  python3 tools/poem_reel.py sheet t1 t2 ...    stills → out/poem_sheet.png
  python3 tools/poem_reel.py render AUDIO.wav   → out/poem.mp4

Audio: the poem track cut from Salim's reference clip (fyp.mp4), 0–41.2 s. Times below are in that track's seconds.
"""
import math, os, random, subprocess, sys
import numpy as np, skia
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from reelkit.kit import *
from reelkit.engine import _font, _mask, BRAND

LEAD, AUDIO_END, TAIL = 0.3, 41.2, 3.6
TOTAL = LEAD + AUDIO_END + TAIL
# verse start, second-hemistich start (audio s) — from pauses in the track
V = [(0.25, 3.2), (6.1, 9.2), (12.0, 15.1), (18.2, 21.25), (24.0, 27.1), (29.7, 32.4), (34.6, 38.2)]
ENDS = [v[0] for v in V[1:]] + [AUDIO_END]
POEM = [
    ('فَلَيْسَتْ هَذِهِ الدُّنْيَا بِشَيْءٍ', 'تَسُوؤُكَ حِقْبَةً وَتَسُرُّ وَقْتَا',
     'This world is nothing: it grieves you for an age, and pleases you for a moment.'),
    ('وَغَايَتُهَا إِذَا فَكَّرْتَ فِيهَا', 'كَفَيْئِكَ أَوْ كَحُلْمِكَ إِنْ حَلَمْتَا',
     'Its end, if you think about it, is like your shadow, or like a dream when you dream.'),
    ('سُجِنْتَ بِهَا وَأَنْتَ لَهَا مُحِبٌّ', 'فَكَيْفَ تُحِبُّ مَا فِيهِ سُجِنْتَا',
     'You are imprisoned in it, yet you love it. How can you love the place you are imprisoned in?'),
    ('وَتُطْعِمُكَ الطَّعَامَ وَعَنْ قَرِيبٍ', 'سَتَطْعَمُ مِنْكَ مَا مِنْهَا طَعِمْتَا',
     'It feeds you, and soon it will feed on you, as you once fed on it.'),
    ('وَتَعْرَى إِنْ لَبِسْتَ لَهَا ثِيَابًا', 'وَتُكْسَى إِنْ مَلَابِسَهَا خَلَعْتَا',
     'Wear its clothes and you are left bare; take them off and you are clothed.'),
    ('وَتَشْهَدُ كُلَّ يَوْمٍ دَفْنَ خِلٍّ', 'كَأَنَّكَ لَا تُرَادُ بِمَا شَهِدْتَا',
     'Every day you watch a friend being buried, as if what you saw had nothing to do with you.'),
    ('وَلَمْ تُخْلَقْ لِتَعْمُرَهَا وَلَكِنْ', 'لِتَعْبُرَهَا فَجِدَّ لِمَا خُلِقْتَا',
     'You were not created to settle in it, but to pass through it. So strive for what you were created for.'),
]
# explanation box under each verse: (main line, font, source/second line)
NOTES = [
    ('حِقبة: زمنًا طويلًا', 'Amiri-Bold.ttf', 'تُحزنك دهرًا… وتُفرحك لحظة'),
    ('فيئك: ظلّك', 'Amiri-Bold.ttf', 'تزول كما يزول الظل، وتنقضي كحُلمٍ تصحو منه'),
    ('قال ﷺ: «الدنيا سجنُ المؤمن وجنّةُ الكافر»', 'Amiri-Bold.ttf', '[رواه مسلم ٢٩٥٦]'),
    ('تُطعمك من خيرها…', 'Amiri-Bold.ttf', 'ثم يأكل ترابُها جسدك كما أكلتَ منها'),
    ('\uFD3F' + 'وَلِبَاسُ ٱلتَّقْوَىٰ ذَٰلِكَ خَيْرٌۭۚ' + '\uFD3E', 'AmiriQuran-Regular.ttf', '[الأعراف: ٢٦]'),
    ('الخِلّ: الصديق', 'Amiri-Bold.ttf', 'تدفن أحبّتك كل يوم… وكأن الموت لا يقصدك'),
    ('قال ﷺ: «كُن في الدنيا كأنك غريبٌ أو عابرُ سبيل»', 'Amiri-Bold.ttf', '[رواه البخاري ٦٤١٦]'),
]
NOTE_Y = 590
CREDIT = 'من تائية أبي إسحاق الإلبيري · بصوت سالم العنزي'
GOLD_T = (246, 214, 150)
ZOOM = 1.22

# ---------------- text layers ----------------
def _build_text():
    f = _font('Amiri-Bold.ttf', 76)
    L = []
    for i, (a, b, en) in enumerate(POEM):
        m1 = _mask(a, f, (W//2, 300), 'mm'); m2 = _mask(b, f, (W//2, 430), 'mm')
        L.append((m1[200:540], m2[200:540]))
    NB = []
    for (a, fnt, b) in NOTES:
        q = fnt.startswith('AmiriQuran')
        m1 = _mask(a, _font(fnt, 34 if q else 38), (W//2, NOTE_Y - (12 if q else 22)), 'mm')
        m2 = _mask(b, _font('Tajawal-Medium.ttf', 28), (W//2, NOTE_Y + (40 if q else 30)), 'mm')
        cols = np.where(m1.any(0) | m2.any(0))[0]
        NB.append((m1[NOTE_Y - 80:NOTE_Y + 80], m2[NOTE_Y - 80:NOTE_Y + 80], max(320, cols.max() - cols.min() + 70)))
    cred = _mask(CREDIT, _font('Tajawal-Medium.ttf', 30), (W//2, 120), 'mm')
    fe = _font('EBGaramond.ttf', 40)
    EN = []
    for (_, _, en) in POEM:
        words, lines, cur = en.split(), [], ''
        for w_ in words:
            tt = (cur + ' ' + w_).strip()
            if cur and fe.getlength(tt) > 900: lines.append(cur); cur = w_
            else: cur = tt
        lines.append(cur)
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); ytop = 1585 - 52*len(lines)/2
        for k, ln in enumerate(lines): d.text((W//2, ytop + 52*k), ln, font=fe, fill=255, anchor='ma')
        y0, y1 = int(ytop - 24), int(ytop + 52*len(lines) + 24)
        m = np.asarray(im, np.float32)/255.; sh = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32)/255.
        EN.append((m[y0:y1], np.clip(sh[y0:y1]*2.2, 0, 1), y0, y1))
    ui = _font('Tajawal-Medium.ttf', 40); uis = _font('Tajawal-Medium.ttf', 32)
    cta = _mask('أرسلها لمن تحب… وتذكّر أنك عابر', ui, (W//2, 1700), 'ma')
    name = np.maximum(_mask(BRAND['name'], uis, (W//2, 1785), 'ma'),
                      0.8*_mask(BRAND['handle'], _font('Tajawal-Medium.ttf', 26), (W//2, 1830), 'ma', 'ltr'))
    return L, cred, EN, cta, name, NB
TXT = None

def over(fr, mask, col, a, y0=0):
    if a <= 0: return fr
    y1 = y0 + mask.shape[0]; mm = (mask*a)[..., None]
    fr[y0:y1] = fr[y0:y1]*(1 - mm) + np.array(col, np.float32)*mm
    return fr

# ---------------- helpers ----------------
def you(cv, x, p, face=1, col=None, heart='light', ha=0.6, y=0.0, a=1.0):
    return figure(cv, x, p, face, col or P['main'], a, heart=heart, heart_a=ha, width=12, glow_r=11, y=y)

def slump_walk(x): return dict(walk(x*0.036), torso=20, head=26, ua1=-4, fa1=4, ua2=4, fa2=8)

def cage(cv, cx, w, h, a, tv):
    """Golden birdcage standing on the floor: straight bars, domed top, base ring and a hook."""
    if a <= 0.01: return
    top = FLOOR - h; r = w/2
    bars = skia.Path()
    n = 9
    for i in range(n):
        u = i/(n - 1); x = cx - r + w*u
        dome = top - math.sqrt(max(0, 1 - ((x - cx)/r)**2))*r*0.65
        bars.moveTo(x, FLOOR - 8); bars.lineTo(x, top); bars.quadTo(x, dome, cx, top - r*0.65)
    for yy in (FLOOR - 8, top, lerp(FLOOR, top, 0.5)):
        bars.moveTo(cx - r, yy); bars.lineTo(cx + r, yy)
    bars.addCircle(cx, top - r*0.65 - 16, 14)
    cv.drawPath(bars, glow_stroke(P['gold'], 0.45*a, 10, 10))
    cv.drawPath(bars, stroke(P['gold'], 0.95*a, 4.5))
    sparkles(cv, tv, a*0.8, cx - r, cx + r, top - 40, FLOOR - 40, n=6)

def mound(cv, cx, w, h, a, col=(92, 74, 60), stone=True):
    if a <= 0.01 or h <= 0.5: return
    p = skia.Path(); p.moveTo(cx - w/2, FLOOR + 1); p.cubicTo(cx - w*0.3, FLOOR - h, cx + w*0.3, FLOOR - h, cx + w/2, FLOOR + 1); p.close()
    cv.drawPath(p, fill(col, a)); cv.drawPath(p, stroke((150, 124, 100), 0.5*a, 2))
    if stone:
        r = skia.RRect.MakeRectXY(skia.Rect(cx + w*0.33, FLOOR - h*0.7 - 70, cx + w*0.33 + 26, FLOOR - h*0.4), 12, 12)
        cv.drawRRect(r, fill((120, 116, 112), a)); cv.drawRRect(r, stroke((70, 66, 64), a, 2))

def dream_bubble(cv, tv, x, y, hx, hy, a, s):
    if a <= 0.01 or s <= 0.01: return
    cv.save(); cv.translate(x, y + 4*math.sin(tv*1.6)); cv.scale(s, s)
    shape = skia.Path()
    for (dx, dy, r) in [(-70, 8, 46), (-32, -26, 52), (22, -30, 52), (70, -2, 46), (44, 34, 42), (-10, 36, 46), (-56, 32, 36)]:
        c = skia.Path(); c.addCircle(dx, dy, r); shape = skia.Op(shape, c, skia.PathOp.kUnion_PathOp) or shape
    cv.drawPath(shape, glow((255, 236, 200), 0.25*a, 18)); cv.drawPath(shape, fill((60, 54, 70), 0.85*a)); cv.drawPath(shape, stroke((230, 210, 170), 0.8*a, 3))
    car(cv, 30, 0.9*a, y=30); gold_bar(cv, -62, 18, 60, a); gold_bar(cv, -30, 18, 60, a); gold_bar(cv, -46, -2, 60, a)
    coin(cv, -10, -40, 12, a, tv, 1); coin(cv, 58, -46, 10, a, tv, 2)
    cv.restore()
    for k, (u, r) in enumerate(((0.35, 11), (0.62, 8), (0.85, 5))):
        cv.drawCircle(lerp(x, hx, u), lerp(y + 70*s, hy - 30, u), r*s, fill((230, 210, 170), 0.8*a))

def burst(cv, x, y, u, col, n=24, R=180, seed=3):
    if not 0 < u < 1: return
    rnd = random.Random(seed)
    for i in range(n):
        ang = rnd.uniform(0, 2*math.pi); d = R*ease(u)*rnd.uniform(0.4, 1)
        cv.drawCircle(x + math.cos(ang)*d, y + math.sin(ang)*d - 40*u, 3, fill(col, 0.9*(1 - u)))

# ---------------- verse scenes: bg(cv, t, tv, h, L) / act(cv, t, tv, h, L)  (t = seconds since the verse began) ----------------
def bg0(cv, t, tv, h, L):
    fl = window(t, h + 1.0, h + 2.5, 0.5)
    dawn_sky(cv, tv, 0.3 + 0.6*fl, sun_x=760, star_a=0.3); hills(cv, 0.3 + 0.5*fl); floor_line(cv)
def act0(cv, t, tv, h, L):
    fl = window(t, h + 1.0, h + 2.5, 0.5)
    for (x, y, j) in ((200, 1000, 0), (560, 970, 1), (900, 1010, 2)):
        dark_cloud(cv, x, y, 0.9*(1 - fl), w=320, tv=tv + j)
    rain(cv, tv, 1 - fl, n=120)
    x = walk_x(t, 0, L, 230, 600)
    p = slump_walk(x)
    p = blend(p, dict(HANDS_UP, head=-18), fl)
    you(cv, x, p, ha=0.35 + 0.4*fl)

def bg1(cv, t, tv, h, L):
    u = 0.85 - 0.6*seg(t, 0, L)
    dawn_sky(cv, tv, u, sun_x=880, star_a=0.6); hills(cv, u); floor_line(cv)
def act1(cv, t, tv, h, L):
    x = 470
    p = dict(STAND, head=-8 + 16*seg(t, 0, 2.0))
    J = you(cv, x, p, face=1, ha=0.45)
    s = ease(seg(t, h - 0.1, h + 0.7)); pop = seg(t, h + 2.0, h + 2.3)
    dream_bubble(cv, tv, 700, 1010, J['head'][0] + 20, J['head'][1], 1 - pop, s*(1 + 0.15*pop))
    burst(cv, 700, 1010, seg(t, h + 2.0, h + 2.9), (240, 220, 180), seed=5)
def fg1(cv, t, tv, h, L):
    """His long shadow on the floor (فيء), stretching away from the low sun, shrinking and fading as it sets."""
    sh = 1 - seg(t, 0.4, L - 0.4)
    if sh <= 0.01: return
    J = fig_joints(470, STAND, 1)
    lit = 0.25 + 0.75*sh                         # warm low sunlight on the ground, so the shadow reads
    cv.drawRect(skia.Rect(-400, FLOOR + 1, W + 400, FLOOR + 110), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR), (0, FLOOR + 110)], [C((214, 150, 110), 0.45*lit), C((214, 150, 110), 0)])))
    cv.save(); cv.translate(470, FLOOR + 2); cv.scale(1, 0.22); cv.skew(-(1.6*sh + 0.2), 0); cv.scale(1, -1); cv.translate(-470, -FLOOR)
    draw_fig(cv, J, (20, 16, 24), 0.85*sh, glow_r=4, width=13)
    cv.restore()

def bg2(cv, t, tv, h, L):
    dawn_sky(cv, tv, 0.55, sun_x=820, star_a=0.4); hills(cv, 0.5); floor_line(cv)
def act2(cv, t, tv, h, L):
    z = lerp(1.0, 0.45, ease(seg(t, h - 0.2, h + 1.8)))
    cv.save(); cv.translate(540, FLOOR); cv.scale(z, z); cv.translate(-540, -FLOOR)
    cage(cv, 540, 360, 430, 1.0, tv)
    hug = dict(STAND, head=14, torso=6, ua1=40, fa1=118, ua2=34, fa2=112)
    press = dict(REACH, torso=6, head=-4, ua1=92, fa1=96, ua2=70, fa2=86)
    u = seg(t, h + 0.6, h + 1.6)
    p = blend(hug, press, u)
    x = lerp(520, 600, u)
    J = you(cv, x, p, face=1, ha=0.3, heart='hollow')
    if u < 1:
        h1, h2 = J['hands']; gold_bar(cv, (h1[0] + h2[0])/2 - 6, (h1[1] + h2[1])/2 + 10, 70, 1 - u)
    if u > 0: gold_bar(cv, 470, FLOOR - 2, 70, u)
    cv.restore()

def bg3(cv, t, tv, h, L):
    dawn_sky(cv, tv, 0.75, sun_x=300, star_a=0.2); hills(cv, 0.7); floor_line(cv)
def act3(cv, t, tv, h, L):
    sink = ease(seg(t, h + 0.2, h + 2.0))
    ra = 1 - seg(t, h + 0.4, h + 1.6)
    cx = 520
    if ra > 0.01:                                  # rug, plates, a candle
        cv.drawRect(skia.Rect(cx - 170, FLOOR - 8, cx + 210, FLOOR + 2), fill((150, 56, 50), ra))
        cv.drawRect(skia.Rect(cx - 160, FLOOR - 6, cx + 200, FLOOR), stroke((222, 170, 90), ra, 2))
        for (px, pw) in ((cx + 70, 70), (cx + 150, 46)):
            cv.drawOval(skia.Rect(px - pw/2, FLOOR - 20, px + pw/2, FLOOR - 8), fill((236, 200, 120), ra))
            cv.drawOval(skia.Rect(px - pw/2 + 8, FLOOR - 18, px + pw/2 - 8, FLOOR - 11), fill((170, 110, 60), ra))
        cv.drawRect(skia.Rect(cx + 190, FLOOR - 34, cx + 198, FLOOR - 8), fill((240, 230, 210), ra))
        cv.drawCircle(cx + 194, FLOOR - 42, 18, glow((255, 200, 120), 0.6*ra*(0.85 + 0.15*math.sin(tv*9)), 10))
        cv.drawCircle(cx + 194, FLOOR - 42, 4, fill((255, 230, 170), ra))
    eat = math.sin(tv*3.2)
    p = dict(SIT, head=6, ua1=36 + 14*eat, fa1=150 + 18*eat, ua2=40, fa2=78)
    cv.save(); cv.clipRect(skia.Rect(0, 0, W, FLOOR + 1))
    you(cv, cx - 40, p, face=1, ha=0.4, y=260*sink, a=1 - 0.3*sink)
    cv.restore()
    mound(cv, cx - 10, 330, 74*sink, seg(t, h + 0.2, h + 0.8), stone=False)
    st = seg(t, h + 1.8, h + 2.4)
    if st > 0: mound(cv, cx - 10, 330, 74, st, stone=True)
    gr = seg(t, h + 2.0, h + 3.0)                   # grass grows from it — the earth "eats" from what it fed
    rnd = random.Random(2)
    for i in range(14):
        gx = cx - 130 + i*19 + rnd.uniform(-5, 5); gy = FLOOR - 74*math.sin(math.pi*(gx - cx + 175)/350)*0.95 + 4
        cv.drawLine(gx, gy, gx + 4*math.sin(tv + i), gy - 18*gr*rnd.uniform(0.6, 1.2), stroke((120, 170, 110), 0.9*gr, 2.5))

def bg4(cv, t, tv, h, L):
    u = 0.5 + 0.2*seg(t, h, h + 2)
    dawn_sky(cv, tv, u, sun_x=820, star_a=0.3); hills(cv, u); floor_line(cv)
def act4(cv, t, tv, h, L):
    x = 520
    off = seg(t, h + 0.1, h + 1.0)           # takes the gold robe off
    clothe = seg(t, h + 0.6, h + 2.2)        # light clothes him
    side_ray(cv, x, clothe, w=320, tv=tv)
    col = tuple(lerp(a, b, clothe) for a, b in zip(P['heed'], P['main']))
    p = blend(dict(STAND, head=-14, torso=-4, ua1=30, fa1=24, ua2=-24, fa2=-16), dict(STAND, head=10, ua1=12, fa1=40, ua2=6, fa2=34), off)
    J = fig_joints(x, p, 1)
    sx, sy = J['sh']; hy = J['hip'][1]
    # the gold robe: lifted off the shoulders and falls apart into gold dust
    ra = 1 - seg(t, h + 0.3, h + 1.3)
    if ra > 0.01:
        lift = -90*ease(off)
        rob = skia.Path(); rob.moveTo(sx - 26, sy + lift); rob.lineTo(sx + 26, sy + lift); rob.lineTo(sx + 78, hy + 110 + lift); rob.lineTo(sx - 78, hy + 110 + lift); rob.close()
        cv.drawPath(rob, glow(P['gold'], 0.5*ra, 18)); cv.drawPath(rob, fill(P['gold'], 0.9*ra)); cv.drawPath(rob, stroke(P['gold_d'], ra, 3))
        for kk in range(5): cv.drawLine(sx - 16 + kk*8, sy + 20 + lift, sx - 50 + kk*25, hy + 100 + lift, stroke(P['gold_d'], 0.5*ra, 2))
        sparkles(cv, tv, ra, sx - 80, sx + 80, sy, hy + 100, n=7)
    burst(cv, sx, hy, seg(t, h + 0.6, h + 1.8), P['gold'], n=34, R=220, seed=9)
    if clothe > 0:                           # a soft robe of light (لباس التقوى)
        rob = skia.Path(); rob.moveTo(sx - 22, sy + 8); rob.lineTo(sx + 22, sy + 8); rob.lineTo(sx + 58, hy + 96); rob.lineTo(sx - 58, hy + 96); rob.close()
        cv.drawPath(rob, glow(P['teal'], 0.45*clothe, 16)); cv.drawPath(rob, fill(P['teal'], 0.35*clothe))
    draw_fig(cv, J, col, 1.0, 11, heart='light' if clothe > 0.3 else 'hollow', heart_a=clothe, width=12)

def bg5(cv, t, tv, h, L):
    dawn_sky(cv, tv, 0.42, sun_x=860, star_a=0.5); hills(cv, 0.35)
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), fill((70, 72, 80), 0.2)); floor_line(cv)
def act5(cv, t, tv, h, L):
    fa = 1 - seg(t, h + 1.0, L + 0.3)
    for i, (gx, pp) in enumerate(((650, dict(SLUMP, head=30)), (735, dict(SLUMP, head=24, ua1=40, fa1=90)), (830, dict(SLUMP, head=34)), (915, dict(SLUMP, head=26, torso=18)))):
        figure(cv, gx, pp, -1, (122, 136, 160), 0.85*fa, s=SC*0.92, width=10, glow_r=4)
    mound(cv, 780, 300, 60*seg(t, 0, h), fa)
    # dunya on the left that he turns back to
    da = seg(t, h + 0.2, h + 1.2)
    for (bx, by) in ((120, FLOOR - 2), (190, FLOOR - 2), (155, FLOOR - 30)): gold_bar(cv, bx, by, 70, da)
    for j, (cx_, cy_) in enumerate(((110, 1260), (210, 1230))): coin(cv, cx_, cy_ + 8*math.sin(tv*1.6 + j), 14, da, tv, j)
    sparkles(cv, tv, da, 70, 260, 1200, 1390, n=5)
    face = lerp(1, -1, ease(seg(t, h, h + 0.6)))
    x = walk_x(t, h + 0.6, L + 0.4, 450, 300)
    p = dict(STAND, head=26, torso=6)
    if t > h + 0.6: p = blend(p, walk(x*0.036), seg(t, h + 0.6, h + 0.9))
    you(cv, x, p, face=face, ha=0.3)

def bg6(cv, t, tv, h, L):
    u = 0.4 + 0.6*seg(t, h, h + 2.5)
    dawn_sky(cv, tv, u, sun_x=930, star_a=0.4); hills(cv, u); near_slopes(cv, u*0.8, right=1000); floor_line(cv)
def act6(cv, t, tv, h, L):
    go = seg(t, h, h + 0.5)
    bricks = min(9, int(t*2.4)) if t < h else 9
    for i in range(bricks):                      # a little wall of gold bricks he keeps building
        r, c = divmod(i, 3)
        bx, by = 300 + c*54 + (27 if r % 2 else 0), FLOOR - 2 - r*26
        cv.drawRect(skia.Rect(bx - 25, by - 24, bx + 25, by), fill(P['gold'], 0.9))
        cv.drawRect(skia.Rect(bx - 25, by - 24, bx + 25, by), stroke(P['gold_d'], 1, 2))
    path_light(cv, 440, W, seg(t, h + 0.2, h + 1.4))
    garden(cv, tv, seg(t, h + 0.5, h + 3.0), ox=900, n=40)
    ga = seg(t, h + 0.4, h + 1.6)
    side_ray(cv, 930, ga, w=300, tv=tv)
    T = t - h
    if t < h:
        x = 520; lay = math.sin(t*2.4*math.pi)
        p = blend(CROUCH, dict(STAND, torso=30, ua1=70, fa1=70, ua2=60, fa2=60), 0.5 + 0.5*lay)
        face = -1
    else:
        face = lerp(-1, 1, ease(seg(t, h, h + 0.4)))
        # walk 0.4–1.2 s, then run (فجدّ) toward the light
        xw = 520 + 150*seg(T, 0.4, 1.6)
        x = xw + 260*ease(seg(T, 1.4, 3.6))
        p = blend(blend(CROUCH, STAND, go), walk(x*0.036), seg(T, 0.4, 0.6))
        p = blend(p, run(x*0.022), seg(T, 1.3, 1.6))
        p = blend(p, dict(STAND, head=-10), seg(T, 3.4, 3.8))
    a = 1 - seg(t, h + 4.0, h + 5.2)                        # walks into the light
    you(cv, x, p, face=face, ha=0.4 + 0.6*go, a=a)

SCENES = [(bg0, act0, None), (bg1, act1, fg1), (bg2, act2, None), (bg3, act3, None), (bg4, act4, None), (bg5, act5, None), (bg6, act6, None)]

# ---------------- frame ----------------
_vig = None
def scene_frame(i, ta, tv):
    s0, h2 = V[i]; L = ENDS[i] - s0
    t, h = ta - s0, h2 - s0
    if i == 6: L = AUDIO_END + TAIL - s0
    bg, act, fg = SCENES[i]
    surf = skia.Surface(W, H); cv = surf.getCanvas()
    bg(cv, t, tv, h, L)
    A = skia.Surface(W, H); ac = A.getCanvas(); ac.clear(skia.ColorTRANSPARENT)
    ac.save(); ac.translate(540, FLOOR); ac.scale(ZOOM, ZOOM); ac.translate(-540, -FLOOR)   # closer than the ayah scenes: more room below the poem
    act(ac, t, tv, h, L); ac.restore(); img = A.makeImageSnapshot()
    cv.save(); cv.clipRect(skia.Rect(0, FLOOR, W, H)); cv.translate(0, 2*FLOOR); cv.scale(1, -1)
    rp = skia.Paint(); rp.setAlphaf(0.22); rp.setImageFilter(skia.ImageFilters.Blur(2, 3)); cv.drawImage(img, 0, 0, skia.SamplingOptions(), rp); cv.restore()
    cv.drawRect(skia.Rect(0, FLOOR, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, FLOOR), (0, FLOOR + 260)], [C((6, 9, 16), 0), C((6, 9, 16), 1)])))
    if fg:
        cv.save(); cv.translate(540, FLOOR); cv.scale(ZOOM, ZOOM); cv.translate(-540, -FLOOR); fg(cv, t, tv, h, L); cv.restore()
    cv.drawImage(img, 0, 0)
    return surf.makeImageSnapshot().toarray()[..., :3][..., ::-1].astype(np.float32)

def frame(tv):
    global TXT, _vig
    if TXT is None: TXT = _build_text()
    L_, cred, EN, cta, name, NB = TXT
    ta = tv - LEAD
    i = max([k for k, (s0, _) in enumerate(V) if ta >= s0 - 0.35] or [0])
    fr = scene_frame(i, ta, tv)
    if i > 0:                                                 # cross-fade from the previous verse's scene
        x = seg(ta, V[i][0] - 0.35, V[i][0] + 0.25)
        if x < 1: fr = fr*x + scene_frame(i - 1, ta, tv)*(1 - x)
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W/2)/(W*0.75))**2 + ((yy - H*0.55)/(H*0.65))**2)
        _vig = np.clip(1 - 0.55*np.clip(d - 0.45, 0, 1)**1.5, 0, 1)[..., None]
    fr *= _vig
    fr = over(fr, cred, (150, 205, 192), 0.8*seg(tv, 0, 0.8))
    for k, (s0, h2) in enumerate(V):
        out = 1 - seg(ta, ENDS[k] - 0.3, ENDS[k] + 0.1) if k < 6 else 1 - seg(ta, AUDIO_END + 0.4, AUDIO_END + 1.0)
        m1, m2 = L_[k]
        fr = over(fr, m1, P['text'], seg(ta, s0 - 0.1, s0 + 0.5)*out, 200)
        fr = over(fr, m2, GOLD_T, seg(ta, h2 - 0.1, h2 + 0.5)*out, 200)
        m1n, m2n, bw = NB[k]                                   # explanation / hadith box
        na = seg(ta, s0 + 0.5, s0 + 1.1)*out
        if na > 0:
            box = np.zeros((160, W), np.float32); x0 = int(W/2 - bw/2); x1 = int(W/2 + bw/2)
            box[8:152, x0:x1] = 1.0
            fr[NOTE_Y - 80:NOTE_Y + 80] = fr[NOTE_Y - 80:NOTE_Y + 80]*(1 - 0.5*na*box[..., None]) + np.array((22, 30, 48), np.float32)*0.5*na*box[..., None]
            edge = np.zeros_like(box); edge[8:10, x0:x1] = edge[150:152, x0:x1] = 1; edge[8:152, x0:x0+2] = edge[8:152, x1-2:x1] = 1
            fr = over(fr, edge, GOLD_T, 0.35*na, NOTE_Y - 80)
            fr = over(fr, m1n, P['text'], na, NOTE_Y - 80)
            fr = over(fr, m2n, (150, 205, 192), na, NOTE_Y - 80)
        m, sh, y0, y1 = EN[k]
        a = seg(ta, s0 + 0.2, s0 + 0.6)*out
        if a > 0:
            fr[y0:y1] *= (1 - 0.5*a*sh[..., None]); fr = over(fr, m, (218, 230, 226), 0.9*a, y0)
    fr = over(fr, cta, P['text'], 0.92*seg(ta, AUDIO_END + 0.6, AUDIO_END + 1.3))
    fr = over(fr, name, P['teal'], 0.45 + 0.4*seg(ta, AUDIO_END + 0.6, AUDIO_END + 1.3))
    f = 1 - seg(tv, TOTAL - 0.6, TOTAL)
    return np.clip(fr*f, 0, 255).astype(np.uint8)

def _chunk(f0, f1, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for n in range(f0, f1): p.stdin.write(frame(n/FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    out = os.path.join(ROOT, 'out'); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'sheet':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(frame(t)).resize((300, 533)) for t in ts]
        S = Image.new('RGB', (300*len(ims), 533))
        for k, im in enumerate(ims): S.paste(im, (300*k, 0))
        S.save(f'{out}/poem_sheet.png'); print(f'{out}/poem_sheet.png')
    elif sys.argv[1] == 'render':
        audio = sys.argv[2]; n = int(TOTAL*FPS); wk = 4
        parts = [(k*n//wk, (k + 1)*n//wk, f'{out}/poem_p{k}.mp4') for k in range(wk)]
        with Pool(wk) as pool: pool.starmap(_chunk, parts)
        open(f'{out}/poem_parts.txt', 'w').write(''.join(f"file '{p}'\n" for *_, p in parts))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{out}/poem_parts.txt', '-i', audio,
                        '-filter_complex', f'[1:a]atrim=0:{AUDIO_END},aresample=44100,aformat=channel_layouts=stereo,adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad,afade=t=out:st={TOTAL-1.2:.2f}:d=1.2[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', f'{TOTAL:.2f}', '-movflags', '+faststart', f'{out}/poem.mp4'], check=True)
        for *_, p in parts: os.remove(p)
        print(f'{out}/poem.mp4')
