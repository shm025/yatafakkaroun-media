"""Ibrahim 14:7 — وَإِذْ تَأَذَّنَ رَبُّكُمْ لَئِن شَكَرْتُمْ لَأَزِيدَنَّكُمْ ۖ وَلَئِن كَفَرْتُمْ إِنَّ عَذَابِى لَشَدِيدٌ
Concept: he scrolls through other people's shiny lives while his own blessings stand around him unnoticed and grey.
The call comes; he looks up, thanks Allah — each blessing lights up and multiplies. Then the camera pulls back to the
other path: a grey "him" who never looked up, under a storm, while his blessings crumble away.
 hook (frame 1)     a question over the scene: «كم نعمة مرّت بك اليوم… ولم تنتبه؟»; close on him scrolling; gold coins
                    and a car float out of the phone (other people's lives); his home, family and tree stand grey.
 وإذ تأذن ربكم      a ring of light spreads across the sky; he looks up from the phone.
 لئن شكرتم          he puts the phone away and looks around: home, family and tree light up in colour one by one;
                    he goes down in sujood of thanks.
 لأزيدنكم           everything multiplies: new trees sprout, flowers spread, lights rise, the morning turns golden.
 ولئن كفرتم         the camera pulls back: on the left, a grey "him" still scrolling, his blessings grey, a storm over him.
 إن عذابي لشديد      lightning; his house cracks and falls, his tree withers and its leaves blow away; he never looks up.
 ending             right: kneeling in du'a in the golden garden; left: the storm fades into the dark.
Words: 0 وإذ 1 تأذن 2 ربكم 3 لئن 4 شكرتم 5 لأزيدنكم 6 ولئن 7 كفرتم 8 إن 9 عذابي 10 لشديد
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 4.8
END_CTA = 'أرسلها لشخص يقارن نفسه بالناس… وقل: الحمد لله'
SFX = [(0.8 + 11.8, 'sfx/boom.wav', 0.18)]

SPLIT = 540                                   # world x of the boundary between the two paths
YOU, FAM, HOUSE, TREE = 785, (598, 648), 1000, 890
GHOST, G_HOUSE, G_TREE = 300, 95, 445
HOUSE_COL = (236, 196, 140)
MUTED = (120, 124, 134)

def plan(T):
    return dict(call=T[1], look=T[1] + 0.4, thank=T[3], sj=T[4] + 0.1, more=T[5], split=T[6], storm=T[7], crash=T[9], end=T[10] + 1.6)

def cam(ta, q):
    v = ease(seg(ta, q['split'] - 0.2, q['split'] + 1.4))
    return lerp(1.45, 1.0, v), lerp(YOU - 40, W/2, v)

def screen_x(xw, z, cx): return W/2 + (xw - cx)*z

def bright(ta, q):
    """How alive his own world is: muted morning → golden as he thanks and it multiplies."""
    return lerp(0.45, 0.7, ease(seg(ta, q['thank'], q['sj'] + 0.8))) + 0.3*ease(seg(ta, q['more'], q['split'] + 0.5))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); z, cx = cam(ta, q); u = bright(ta, q)
    dawn_sky(cv, tv, u, sun_x=880, star_a=0.0)
    # the call: a ring of light across the sky
    rg = seg(ta, q['call'], q['call'] + 1.8)
    if 0 < rg < 1:
        cv.drawCircle(W/2, 300, 80 + 900*ease(rg), glow_stroke((236, 252, 244), 0.6*(1 - rg), 6, 12))
    hills(cv, u); near_slopes(cv, u, left=110, right=1010, h=100)
    # the other path: a storm over the left part of the screen only
    sa = seg(ta, q['split'], q['split'] + 1.0)
    if sa > 0:
        bx = screen_x(SPLIT, z, cx)
        cv.save(); cv.clipRect(skia.Rect(0, 0, bx, H))
        cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, 0), (0, FLOOR)], [C((12, 14, 20), 0.9*sa), C((26, 30, 40), 0.85*sa)])))
        for i, (x, y) in enumerate(((60, 860), (240, 820), (420, 880))):
            dark_cloud(cv, screen_x(x, z, cx), y, 0.95*sa, 330, tv)
        cv.save(); cv.clipRect(skia.Rect(0, 930, W, FLOOR)); rain(cv, tv, a=sa*seg(ta, q['storm'], q['storm'] + 0.8), n=90); cv.restore()
        f = seg(ta, q['crash'], q['crash'] + 0.06)*(1 - seg(ta, q['crash'] + 0.1, q['crash'] + 0.6))
        if f > 0:
            cv.drawRect(skia.Rect(0, 0, bx, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
                [(0, 0), (0, FLOOR)], [C((200, 210, 235), 0.0), C((200, 210, 235), 0.4*f)])))
            bolt = skia.Path(); x, y = screen_x(G_HOUSE + 40, z, cx), 900; bolt.moveTo(x, y); rnd = random.Random(2)
            while y < FLOOR - 180: x += rnd.uniform(-30, 30); y += rnd.uniform(40, 70); bolt.lineTo(x, y)
            cv.drawPath(bolt, glow_stroke((210, 220, 255), 0.8*f, 6, 8)); cv.drawPath(bolt, stroke((245, 248, 255), f, 2.5))
        cv.restore()
        cv.drawLine(bx, 900, bx, FLOOR, glow_stroke((230, 236, 240), 0.25*sa, 3, 18))     # a soft seam between the two paths

def house(cv, x, g, a=1.0, crack=0.0, tv=0.0):
    """A small home. g 0→1: unnoticed grey → warm colour with lit windows. crack 0→1 breaks it and the pieces fall."""
    if a <= 0.01: return
    col = tuple(lerp(m, c, g) for m, c in zip(MUTED, (210, 190, 170)))
    rnd = random.Random(int(x))
    parts = [skia.Rect(x - 70, FLOOR - 120, x, FLOOR), skia.Rect(x, FLOOR - 120, x + 70, FLOOR)]
    for i, r in enumerate(parts):
        dy = 140*crack*crack*(1 + i*0.3); rot = (18 if i else -16)*crack
        cv.save(); cv.translate(r.centerX(), r.centerY() + dy*0.4); cv.rotate(rot); cv.translate(-r.centerX(), -r.centerY())
        cv.drawRect(r, fill(col, a*(1 - 0.7*crack))); cv.restore()
    roof = skia.Path(); roof.moveTo(x - 86, FLOOR - 118); roof.lineTo(x, FLOOR - 190); roof.lineTo(x + 86, FLOOR - 118); roof.close()
    cv.save(); cv.translate(0, 180*crack*crack); cv.rotate(10*crack)
    cv.drawPath(roof, fill(tuple(lerp(m, c, g) for m, c in zip((96, 98, 108), (170, 96, 80))), a*(1 - 0.8*crack))); cv.restore()
    if crack < 0.2:
        for wx in (x - 40, x + 22):
            win = skia.Rect(wx, FLOOR - 92, wx + 22, FLOOR - 66)
            cv.drawRect(win, fill(tuple(lerp(m, c, g) for m, c in zip((70, 74, 84), HOUSE_COL)), a))
            if g > 0.3: cv.drawRect(win, glow(HOUSE_COL, 0.5*g*a, 10))
        cv.drawRect(skia.Rect(x - 8, FLOOR - 50, x + 10, FLOOR), fill((80, 70, 66), a))

def scarf(cv, J, col, a):
    s = J['s']; hx, hy = J['head']; sx, sy = J['sh']; r = HR*s*1.3
    p = skia.Path(); p.addCircle(hx, hy, r)
    d = skia.Path(); d.moveTo(hx - r*0.95, hy + r*0.2); d.quadTo(sx - r*1.1, sy - 4*s, sx - r*0.9, sy + 12*s)
    d.lineTo(sx + r*0.9, sy + 12*s); d.quadTo(sx + r*1.1, sy - 4*s, hx + r*0.95, hy + r*0.2); d.close()
    cv.drawPath(skia.Op(p, d, skia.PathOp.kUnion_PathOp) or p, fill(col, 0.9*a))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); z, cx = cam(ta, q)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)
    g_house = ease(seg(ta, q['thank'] + 0.1, q['thank'] + 0.7))
    g_fam = ease(seg(ta, q['thank'] + 0.4, q['thank'] + 1.0))
    g_tree = ease(seg(ta, q['thank'] + 0.7, q['thank'] + 1.3))
    more = ease(seg(ta, q['more'], q['more'] + 2.4))

    # ---- the other path (left): never looked up ----
    sa = seg(ta, q['split'], q['split'] + 1.0)
    if sa > 0:
        cr = seg(ta, q['crash'] + 0.1, q['crash'] + 1.4)
        house(cv, G_HOUSE, 0.0, sa, crack=cr, tv=tv)
        round_tree(cv, G_TREE, FLOOR, 0.95, a=sa, leaf=(110, 116, 112), bare=ease(seg(ta, q['crash'] + 0.3, q['crash'] + 1.8)))
        if 0 < cr:
            rnd = random.Random(6)
            for i in range(16):
                lf = cr*1.2 - i*0.03
                if 0 < lf < 1: cv.drawCircle(G_TREE + rnd.uniform(-80, 60) - 300*lf, FLOOR - 230 + 200*lf + 15*math.sin(tv*6 + i), 4, fill((110, 116, 112), (1 - lf)*sa))
        gp = dict(STAND, torso=14, head=28, ua1=30, fa1=116 + 5*math.sin(tv*10), ua2=22, fa2=110)
        gJ = figure(cv, GHOST, gp, 1, P['heed'], 0.85*sa, heart='hollow', width=11, glow_r=4)
        phone_glow(cv, tv, gJ['hands'][0][0] - 6, gJ['hands'][0][1] - 14, a=sa, s=0.26)

    # ---- his own world (right) ----
    garden(cv, tv, 1.3*more, ox=YOU, seed=31, n=70, spread=0.6, x0=SPLIT + 20, x1=W + 300)
    for (x, d, sc) in ((1075, 0.0, 0.6), (560, 0.45, 0.45)):
        round_tree(cv, x, FLOOR, sc*ease(seg(more, d, d + 0.5)), leaf=(98, 168, 112), fruit=(240, 150, 88))
    leaf = tuple(lerp(m, c, g_tree) for m, c in zip((110, 116, 112), (98, 168, 112)))
    round_tree(cv, TREE, FLOOR, 1.05, leaf=leaf, fruit=(240, 150, 88) if g_tree > 0.05 else None, fruit_a=g_tree)
    house(cv, HOUSE, g_house, 1.0, tv=tv)
    # family: mother and child, waving once they're noticed
    for i, (fx, sc) in enumerate(((FAM[0], 0.92), (FAM[1], 0.55))):
        wave = g_fam*(0.5 + 0.5*math.sin(tv*5 + i))
        fp = dict(STAND, ua1=lerp(10, 150, wave*g_fam), fa1=lerp(20, 170, wave*g_fam))
        col = tuple(lerp(m, c, g_fam) for m, c in zip(MUTED, (214, 224, 236)))
        J = figure(cv, fx, fp, 1, col, 1.0, s=SC*sc, heart='light', heart_a=0.2 + 0.6*g_fam, width=11, glow_r=3 + 6*g_fam)
        if i == 0: scarf(cv, J, tuple(lerp(m, c, g_fam) for m, c in zip(MUTED, (226, 232, 240))), 1.0)
    # lights rising and multiplying from each blessing
    if more > 0:
        rnd = random.Random(12)
        for i in range(int(6 + 26*more)):
            bx = rnd.choice((HOUSE, TREE, FAM[0], FAM[1], 560, 1075)) + rnd.uniform(-40, 40)
            uu = (tv*0.3 + rnd.random()) % 1
            cv.drawCircle(bx, FLOOR - 60 - 260*uu, 2.6, fill((255, 240, 200), 0.85*more*math.sin(math.pi*uu)))
    # "you"
    face = 1.0 if ta < q['look'] else lerp(1.0, -1.0, ease(seg(ta, q['thank'] + 0.2, q['thank'] + 0.8)))
    p = dict(STAND, torso=14, head=28, ua1=30, fa1=116 + 5*math.sin(tv*10)*(1 - seg(ta, q['look'], q['look'] + 0.3)), ua2=22, fa2=110)
    p = blend(p, dict(STAND, head=-18, ua1=30, fa1=110, ua2=22, fa2=104), seg(ta, q['look'], q['look'] + 0.6))       # looks up at the call
    p = blend(p, dict(STAND, head=-4), seg(ta, q['thank'], q['thank'] + 0.5))                                         # phone away, looks around
    if ta >= q['sj']:
        p = sujood_motion(ta, q['sj'], q['split'] - 0.2, down=1.2, up=1.3, start=dict(STAND, head=-4))
        dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
        p = blend(p, dua, seg(ta, q['split'] + 1.0, q['split'] + 2.0))
    ha = 0.35 + 0.65*seg(ta, q['thank'], q['thank'] + 1.0)
    J = figure(cv, YOU, p, face, P['main'], 1.0, heart='light', heart_a=ha, width=12, glow_r=11)
    pa = 1 - seg(ta, q['thank'] - 0.1, q['thank'] + 0.4)
    if pa > 0.01:
        h1 = J['hands'][0]
        phone_glow(cv, tv, h1[0] - 6, h1[1] - 14, a=pa, s=0.26)
        if ta < q['look']:            # other people's shiny lives floating out of the phone
            for i in range(5):
                uu = (tv*0.6 + i*0.2) % 1
                coin(cv, h1[0] + 30*math.sin(i*2.1) + 20*uu, h1[1] - 30 - 150*uu, 9, pa*math.sin(math.pi*uu), tv, i)
    cv.restore()

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('كم نعمة مرّت بك اليوم', 72, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('… ولم تنتبه؟', 92, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)
