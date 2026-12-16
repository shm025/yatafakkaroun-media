"""Luqman 31:16 — يَٰبُنَىَّ إِنَّهَآ إِن تَكُ مِثْقَالَ حَبَّةٍۢ مِّنْ خَرْدَلٍۢ فَتَكُن فِى صَخْرَةٍ أَوْ فِى ٱلسَّمَٰوَٰتِ أَوْ فِى ٱلْأَرْضِ يَأْتِ بِهَا ٱللَّهُ ۚ إِنَّ ٱللَّهَ لَطِيفٌ خَبِيرٌۭ
Concept (Ibn Kathir / al-Sa'di / al-Muyassar: any deed — good or bad — even the weight of a mustard seed, hidden in a
rock, in the heavens or in the earth, Allah will bring it forth; nothing is hidden from Him): a father and his son sit
on a Beirut rooftop at night (ordinary faceless figures — not Luqman). Two tiny seeds float above the father's palm —
a light one (a good deed no one saw) and a dark one (a small hidden wrong). The seeds travel: deep inside a rock, lost
among countless stars, buried under the earth — and then rise back into the light.
 hook (frame 1)   «فعلتَ شيئًا لم يرَه أحد؟» rooftop at night: string lights, lit windows, the moon.
 يا بني           the father turns to his son (the son is "you", in white).
 مثقال حبة من خردل  he opens his palm: two tiny seeds appear above it; a ring shows how small they are.
 فتكن في صخرة      the world becomes a mountain of rock; the seeds sink into a crack, deep inside.
 أو في السماوات    the world becomes deep space; the seeds drift, tiny, among countless stars.
 أو في الأرض       the world becomes a cut through the earth; the seeds sink deep under the soil and roots.
 يأت بها الله      a column of light comes down; the seeds rise from the depths back to the rooftop, before the son.
 إن الله لطيف خبير  the light seed settles into a small pot and sprouts into a glowing plant; the son looks up to the
                  sky with his hand on his heart.
Words: 0 يا بني 1 إنها 2 إن 3 تك 4 مثقال 5 حبة 6 من 7 خردل 8 فتكن 9 في 10 صخرة 11 أو 12 في 13 السماوات 14 أو 15 في
       16 الأرض 17 يأت 18 بها 19 الله 20 إن 21 الله 22 لطيف 23 خبير
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.4
END_CTA = 'أرسلها لشخص يعمل الخير في الخفاء'

SLATE = (160, 176, 204)
LIGHT = (255, 226, 160)
X_FATHER, X_SON, X_POT = 330, 670, 500
REST = [(482, 1170), (520, 1186)]          # where the seeds come back to, between father and son

def plan(T):
    return dict(turn=T[0], palm=T[4] - 0.3, seeds=T[4] + 0.2, ring=T[7],
                rock0=T[8] - 0.2, into0=T[8] + 0.2, into1=T[9] + 0.6,
                sky0=T[11] - 0.3, drift1=T[13] + 0.6, earth0=T[14] - 0.3, sink1=T[16] + 0.3,
                beam=T[17] - 0.2, rise0=T[17] + 0.1, rise1=T[18] + 1.0, home0=T[18] - 0.4,
                pot0=T[22], sprout1=T[23] + 1.2, look=T[23])

def weights(ta, q):
    """crossfade weights of the four worlds: rooftop, rock, space, earth."""
    r1 = seg(ta, q['rock0'], q['rock0'] + 1.0)
    s1 = seg(ta, q['sky0'], q['sky0'] + 0.9)
    e1 = seg(ta, q['earth0'], q['earth0'] + 0.9)
    h1 = seg(ta, q['home0'], q['home0'] + 1.2)
    roof = (1 - r1) + h1
    rock = r1*(1 - s1)
    space = s1*(1 - e1)
    earth = e1*(1 - h1)
    return roof, rock, space, earth

# ---------------- worlds ----------------
_rb = random.Random(4)
BUILDINGS = []
x = -20
while x < W + 20:
    w = _rb.uniform(70, 150); h = _rb.uniform(110, 330)
    BUILDINGS.append((x, w, h, [(_rb.random() < 0.38, _rb.uniform(0, 6)) for _ in range(40)], _rb.random() < 0.4))
    x += w + _rb.uniform(-10, 14)
HORIZON_Y = 1318

def rooftop(cv, tv):
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, HORIZON_Y)], [C((8, 12, 26)), C((22, 26, 52)), C((70, 56, 86))], [0, 0.62, 1])))
    stars(cv, tv, 0.9)
    cv.drawCircle(170, 960, 120, glow((230, 236, 255), 0.25, 50))
    cv.drawCircle(170, 960, 46, fill((240, 242, 250), 1))
    cv.drawCircle(150, 952, 9, fill((214, 218, 232), 1)); cv.drawCircle(186, 976, 6, fill((214, 218, 232), 1))
    for (x, w, h, wins, tank) in BUILDINGS:
        top = HORIZON_Y - h
        cv.drawRect(skia.Rect(x, top, x + w, HORIZON_Y), fill((24, 26, 46), 1))
        if tank:
            cv.drawRect(skia.Rect(x + w*0.3, top - 22, x + w*0.3 + 26, top), fill((30, 32, 52), 1))
            cv.drawLine(x + w*0.7, top, x + w*0.7, top - 40, stroke((40, 42, 64), 1, 3))
        cols, rows = int(w//26), int(h//34)
        for i in range(min(rows*cols, 40)):
            lit, ph = wins[i]
            if not lit: continue
            cx, cy = x + 10 + (i % cols)*26, top + 14 + (i//cols)*34
            if cy > HORIZON_Y - 16: continue
            a = 0.75 + 0.25*math.sin(tv*0.7 + ph)
            cv.drawRect(skia.Rect(cx, cy, cx + 12, cy + 16), fill((255, 210, 140), a))
    cv.drawRect(skia.Rect(0, HORIZON_Y - 4, W, HORIZON_Y + 4), glow((255, 190, 140), 0.35, 30))
    cv.drawRect(skia.Rect(0, HORIZON_Y, W, HORIZON_Y + 26), fill((52, 50, 66), 1))            # parapet
    cv.drawLine(0, HORIZON_Y, W, HORIZON_Y, stroke((92, 90, 110), 1, 2))
    cv.drawRect(skia.Rect(0, HORIZON_Y + 26, W, FLOOR + 2), fill((70, 66, 80), 1))             # roof
    tx = 965                                                                                  # water tank
    cv.drawRect(skia.Rect(tx - 44, 1210, tx + 44, 1300), fill((58, 62, 82), 1))
    cv.drawOval(skia.Rect(tx - 44, 1198, tx + 44, 1222), fill((76, 80, 102), 1))
    for lx in (tx - 36, tx + 36): cv.drawLine(lx, 1300, lx, 1372, stroke((58, 62, 82), 1, 6))
    # string lights
    p = skia.Path(); p.moveTo(-10, 1040); p.quadTo(W/2, 1150, W + 10, 1030)
    cv.drawPath(p, stroke((40, 40, 52), 1, 2))
    for i in range(19):
        u = i/18; x0 = lerp(-10, W + 10, u)
        y0 = (1 - u)**2*1040 + 2*(1 - u)*u*1150 + u*u*1030 + 10
        a = 0.8 + 0.2*math.sin(tv*2.4 + i*1.3)
        col = [(255, 214, 150), (255, 190, 160), (230, 236, 190)][i % 3]
        cv.drawCircle(x0, y0, 22, glow(col, 0.45*a, 14)); cv.drawCircle(x0, y0, 6, fill(col, a))

CRACKS = [[(random.Random(k).uniform(0, W), 900)] for k in range(7)]
def rock_world(cv, tv):
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, 900)], [C((10, 10, 16)), C((30, 28, 34))])))
    p = skia.Path(); p.moveTo(-10, H)
    rnd = random.Random(12)
    for x in range(-10, W + 41, 40): p.lineTo(x, 900 + 40*math.sin(x*0.011) + rnd.uniform(-18, 18))
    p.lineTo(W + 10, H); p.close()
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 880), (0, 1420)], [C((104, 98, 98)), C((48, 46, 52))])))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    for i in range(9):                                   # strata
        y = 960 + i*52
        pp = skia.Path(); pp.moveTo(-10, y)
        for x in range(-10, W + 41, 40): pp.lineTo(x, y + 10*math.sin(x*0.013 + i))
        cv.drawPath(pp, stroke((70, 66, 70), 0.5, 3))
    rnd = random.Random(3)
    for k in range(8):                                   # cracks
        x, y = rnd.uniform(40, W - 40), rnd.uniform(940, 1250)
        pp = skia.Path(); pp.moveTo(x, y)
        for s in range(6):
            x += rnd.uniform(-26, 26); y += rnd.uniform(14, 34); pp.lineTo(x, y)
        cv.drawPath(pp, stroke((32, 30, 36), 0.9, 3))
    cv.restore()
    for (x, y, r) in ((150, 1360, 90), (900, 1380, 120), (380, 1400, 60)):
        cv.drawOval(skia.Rect(x - r, y - r*0.6, x + r, y + r*0.4), fill((60, 58, 64), 1))
    cv.drawRect(skia.Rect(0, FLOOR - 1, W, FLOOR + 2), fill((40, 38, 44), 1))

SPACE_STARS = [(random.Random(i).uniform(0, W), random.Random(i + 999).uniform(0, FLOOR), random.Random(i + 77).uniform(0.6, 2.6), random.Random(i + 5).uniform(0, 6)) for i in range(320)]
def space_world(cv, tv):
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, FLOOR)], [C((4, 6, 16)), C((14, 12, 34))])))
    cv.save(); cv.translate(W/2, 1080); cv.rotate(-18)
    cv.drawOval(skia.Rect(-700, -110, 700, 110), glow((120, 96, 190), 0.35, 60))
    cv.drawOval(skia.Rect(-520, -50, 520, 50), glow((200, 170, 240), 0.25, 40))
    cv.restore()
    for (x, y, r, ph) in SPACE_STARS:
        a = 0.45 + 0.35*math.sin(tv*1.7 + ph)
        cv.drawCircle(x, y, r, fill((236, 240, 255), a))
    cv.drawCircle(940, 1560, 430, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(600, 1150), (1100, 1600)], [C((92, 120, 190)), C((20, 24, 46))])))
    cv.drawCircle(940, 1560, 430, glow_stroke((150, 190, 255), 0.6, 3, 8))

def earth_world(cv, tv):
    cv.drawRect(skia.Rect(0, 0, W, 880), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, 880)], [C((10, 14, 26)), C((34, 40, 58))])))
    layers = [(880, (64, 92, 62)), (900, (88, 64, 46)), (990, (116, 84, 58)), (1090, (98, 90, 82)), (1200, (74, 66, 66)), (1300, (52, 44, 44))]
    for i, (y, col) in enumerate(layers):
        y2 = layers[i + 1][0] if i + 1 < len(layers) else H
        pp = skia.Path(); pp.moveTo(-10, y)
        for x in range(-10, W + 41, 40): pp.lineTo(x, y + (6*math.sin(x*0.015 + i*2) if i else 0))
        pp.lineTo(W + 10, H); pp.lineTo(-10, H); pp.close()
        cv.drawPath(pp, fill(col, 1))
    rnd = random.Random(9)
    for k in range(40):                                  # pebbles and stones
        x, y = rnd.uniform(0, W), rnd.uniform(1000, 1390); r = rnd.uniform(4, 16)
        cv.drawOval(skia.Rect(x - r, y - r*0.6, x + r, y + r*0.6), fill((136, 124, 112) if y < 1200 else (92, 86, 88), 1))
    for k in range(7):                                   # roots
        x, y = 80 + k*150 + rnd.uniform(-30, 30), 900
        pp = skia.Path(); pp.moveTo(x, y)
        for s in range(7):
            x += rnd.uniform(-20, 20); y += rnd.uniform(18, 30); pp.lineTo(x, y)
        cv.drawPath(pp, stroke((150, 118, 84), 0.9, 4 - 0.3*k % 3))
    for k in range(30):                                  # grass on top
        x = k*37 + 10
        cv.drawLine(x, 882, x + 5*math.sin(tv*1.4 + k), 866, stroke((120, 170, 110), 0.9, 3))

# ---------------- seeds ----------------
def _bez(p0, p1, e, lift):
    return lerp(p0[0], p1[0], e), lerp(p0[1], p1[1], e) - lift*math.sin(math.pi*e)

def seed_positions(ta, tv, q, palm):
    out = []
    for i in range(2):
        start = (palm[0] - 12 + 30*i, palm[1] - 34 - 6*i)
        rock = (628 + 28*i, 1148 + 10*i)
        sky = (560 + 170*i, 1030 + 30*i)
        earth = (600 + 92*i, 1290 + 16*i)
        home = REST[i]
        p = start
        e = ease(seg(ta, q['into0'], q['into1'])); p = _bez(p, rock, e, 120)
        e = ease(seg(ta, q['sky0'], q['drift1'])); p = _bez(p, sky, e, 60)
        e = ease(seg(ta, q['earth0'], q['sink1'])); p = _bez(p, earth, e, -40)
        e = ease(seg(ta, q['rise0'], q['rise1'])); p = _bez(p, home, e, 80)
        if i == 0:
            e = ease(seg(ta, q['pot0'], q['pot0'] + 0.9)); p = _bez(p, (X_POT, FLOOR - 46), e, 20)
        bob = 4*math.sin(tv*2 + i*2)*(1 - seg(ta, q['pot0'], q['pot0'] + 0.9)*(i == 0))
        out.append((p[0], p[1] + bob))
    return out

def draw_seed(cv, x, y, light, s=1.0, a=1.0, ring=0.0):
    if light:
        cv.drawCircle(x, y, 22*s, glow(LIGHT, 0.6*a, 12))
        cv.drawOval(skia.Rect(x - 6*s, y - 4.5*s, x + 6*s, y + 4.5*s), fill((255, 248, 224), a))
    else:
        cv.drawCircle(x, y, 16*s, glow((170, 70, 90), 0.45*a, 10))
        cv.drawOval(skia.Rect(x - 6*s, y - 4.5*s, x + 6*s, y + 4.5*s), fill((26, 20, 30), a))
        cv.drawOval(skia.Rect(x - 6*s, y - 4.5*s, x + 6*s, y + 4.5*s), stroke((200, 110, 120), 0.8*a, 1.5))
    if ring > 0:
        cv.drawCircle(x, y, 26 + 10*ring, stroke((255, 255, 255), 0.6*ring, 2.5))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    ws = weights(ta, q)
    for fn, w in zip((rooftop, rock_world, space_world, earth_world), ws):
        if w <= 0.002: continue
        if w >= 0.998: fn(cv, tv); continue
        cv.saveLayerAlpha(None, int(255*w)); fn(cv, tv); cv.restore()

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    roof = weights(ta, q)[0]
    # father (slate) and son ("you", white) sitting on the roof, facing each other
    pf = dict(KNEEL_REST, torso=4, head=4)
    pf = blend(pf, dict(KNEEL_REST, torso=8, head=10, ua1=70, fa1=96), seg(ta, q['palm'], q['palm'] + 0.6))
    pf = blend(pf, dict(KNEEL_REST, torso=6, head=-8, ua1=40, fa1=60), seg(ta, q['look'] - 0.2, q['look'] + 0.6))
    Jf = figure(cv, X_FATHER, pf, 1, SLATE, roof, s=SC*1.02, heart='light', heart_a=0.5, width=11, glow_r=4)
    ps = dict(KNEEL_REST, torso=2, head=6 + 2*math.sin(tv*1.3))
    ps = blend(ps, dict(KNEEL_REST, torso=10, head=18), seg(ta, q['seeds'], q['seeds'] + 0.6))
    ps = blend(ps, dict(KNEEL_REST, torso=6, head=14), seg(ta, q['rise1'] - 0.5, q['rise1']))
    ps = blend(ps, dict(KNEEL_REST, torso=-4, head=-22, ua1=-48, fa1=96), seg(ta, q['look'], q['look'] + 0.8))
    figure(cv, X_SON, ps, -1, P['main'], roof, s=SC*0.8, heart='light', heart_a=0.3 + 0.7*seg(ta, q['look'], q['look'] + 1.2), width=11, glow_r=10)

    # the little pot, and the sprout from the light seed
    if roof > 0.01:
        pot = skia.Path(); pot.moveTo(X_POT - 26, FLOOR - 40); pot.lineTo(X_POT + 26, FLOOR - 40); pot.lineTo(X_POT + 19, FLOOR); pot.lineTo(X_POT - 19, FLOOR); pot.close()
        cv.drawPath(pot, fill((176, 104, 76), roof)); cv.drawRect(skia.Rect(X_POT - 29, FLOOR - 46, X_POT + 29, FLOOR - 38), fill((196, 120, 88), roof))
        g = ease(seg(ta, q['pot0'] + 0.7, q['sprout1']))
        if g > 0:
            top = FLOOR - 46 - 92*g
            cv.drawLine(X_POT, FLOOR - 46, X_POT + 4*math.sin(tv), top, stroke((130, 200, 130), 1, 4))
            for sd, ly in ((-1, 0.55), (1, 0.75), (-1, 0.95)):
                if g < ly*0.8: continue
                lg = clamp((g - ly*0.8)/0.3)
                y = lerp(FLOOR - 46, top, ly)
                leaf = skia.Path(); leaf.moveTo(X_POT, y); leaf.quadTo(X_POT + sd*26*lg, y - 18*lg, X_POT + sd*40*lg, y - 4*lg); leaf.quadTo(X_POT + sd*20*lg, y + 6*lg, X_POT, y)
                cv.drawPath(leaf, fill((140, 214, 140), 1))
            cv.drawCircle(X_POT, top, 60*g, glow(LIGHT, 0.4*g, 30))
            glow_flower(cv, X_POT, top + 2, g*clamp((g - 0.7)/0.3), 1.0, tv, LIGHT, 3)

    # the beam of light: «يأت بها الله»
    bm = window(ta, q['beam'], q['rise1'] + 0.8, 0.6)
    if bm > 0:
        light_beam(cv, 600, a=0.75*bm, w=260, col=LIGHT)

    # the seeds
    sa = ease(seg(ta, q['seeds'], q['seeds'] + 0.5))
    if sa > 0:
        palm = Jf['hands'][0]
        pos = seed_positions(ta, tv, q, palm)
        inside = window(ta, q['into1'] - 0.2, q['sky0'] + 0.3, 0.3)
        ring = window(ta, q['ring'] - 0.2, q['ring'] + 1.2, 0.3) + 0.8*window(ta, q['sky0'] + 0.6, q['drift1'], 0.4)
        bright = seg(ta, q['beam'], q['rise1'])
        for i, (x, y) in enumerate(pos):
            if i == 0 and ta > q['sprout1']: continue
            s = (1 - 0.35*window(ta, q['sky0'] + 0.2, q['drift1'] + 0.4, 0.4))*(1 + 0.25*bright)
            draw_seed(cv, x, y, i == 0, s=1.5*s*sa*(0.6 + 0.4*sa), a=(1 - 0.35*inside), ring=ring)
        if inside > 0:      # deep inside the rock: a soft x-ray window around them
            cx, cy = 642, 1155
            cv.drawCircle(cx, cy, 70, stroke((220, 220, 230), 0.35*inside, 2))
            cv.drawCircle(cx, cy, 90, glow_stroke((255, 236, 200), 0.3*inside, 3, 10))

def foreground(cv, k):
    tv = k.tv
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('فعلتَ شيئًا', 76, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('لم يرَه أحد؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)

SFX = [(0.7 + 4.4, 'sfx/pop.wav', 0.08)]
