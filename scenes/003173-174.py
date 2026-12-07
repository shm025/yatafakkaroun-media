"""Aal-Imran 3:173–174 — ٱلَّذِينَ قَالَ لَهُمُ ٱلنَّاسُ إِنَّ ٱلنَّاسَ قَدْ جَمَعُوا۟ لَكُمْ فَٱخْشَوْهُمْ فَزَادَهُمْ إِيمَٰنًا وَقَالُوا۟ حَسْبُنَا ٱللَّهُ وَنِعْمَ ٱلْوَكِيلُ …
Concept: a scaremonger warns a small band of believers that a huge army has gathered; their faith only grows,
they say «حسبنا الله ونعم الوكيل», the storm breaks on a dome of light, and they return safe into a dawn.
(The believers are generic figures — no prophet is shown.)
 frame 1 · الذين        warm dusk, close and moving: four believers ("you" in white) walk together.
 قال لهم الناس         a grey man runs in from the left, waving his arms.
 إن الناس قد جمعوا لكم  he points back; the camera pulls out: a dark army with red eyes, spears and torches marches in;
                        the sky turns blood-dark.
 فاخشوهم               the army advances, a dust storm starts, the grey man cowers.
 فزادهم إيمانا          instead of shrinking, their hearts flare and light links them; they stand closer and straighter.
 وقالوا حسبنا الله ونعم الوكيل  hands raised; a dome of light forms over them; the storm splits around it; the grey man flees.
 174 فانقلبوا بنعمة من الله وفضل  they turn for home with lights in their hands; the army crumbles into dust; dawn breaks.
 لم يمسسهم سوء          the last dark wisps fade before they touch them.
 واتبعوا رضوان الله     a path of light ahead; they walk on it towards the sunrise.
 والله ذو فضل عظيم      the sun rises, the land blooms; they stop and look at it.
Words: 0 الذين 1 قال 2 لهم 3 الناس 4 إن 5 الناس 6 قد 7 جمعوا 8 لكم 9 فاخشوهم 10 فزادهم 11 إيمانا 12 وقالوا 13 حسبنا 14 الله
       15 ونعم 16 الوكيل 17 ۝ | 18 فانقلبوا 19 بنعمة 20 من 21 الله 22 وفضل 23 لم 24 يمسسهم 25 سوء 26 واتبعوا 27 رضوان 28 الله
       29 والله 30 ذو 31 فضل 32 عظيم 33 ۝
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.6
AYAH_JOIN = (0.12, 0.05)
END_CTA = 'أرسلها لشخص خائف من الغد… حسبنا الله ونعم الوكيل'
SFX = [(8.2, 'sfx/boom.wav', 0.22), (10.4, 'sfx/storm.wav', 0.13)]

BX = [545, 655, 765, 875]           # believers; index 1 is "you"
SCL = [0.94, 1.0, 0.96, 0.92]
MSG_X = 420
RED = (200, 70, 60)
DARK = (26, 20, 26)

def plan(T):
    return dict(warn=T[1], point=T[4], army=T[6] - 0.2, fear=T[9], iman=T[10], hands=T[13] - 0.3, dome=T[13], flee=T[12],
                back=T[18], gifts=T[19], crumble=T[19] + 0.3, gone=T[22] + 0.8, w0=T[18] + 0.2, w1=T[22] + 1.2,
                path=T[26], stop=T[29] + 0.4)

def world(ta, q):
    return lerp(lerp(0.7, 0.0, ease(seg(ta, 0.6, q['army'] + 1.0))), 1.0, ease(seg(ta, q['w0'], q['w1'])))

def threat(ta, q):
    return ease(seg(ta, q['army'], q['army'] + 1.6)) * (1 - ease(seg(ta, q['crumble'], q['gone'])))

def group_dx(ta, q):
    """How far the believers have walked home (to the right) after فانقلبوا."""
    t0, t1 = q['back'] + 0.7, q['stop']
    return 46.0*clamp(ta - t0, 0, t1 - t0) - 46.0*0.5*0.6*seg(ta, t1 - 0.6, t1)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world(ta, q); th = threat(ta, q)
    dawn_sky(cv, tv, u, sun_x=900, star_a=0.3)
    if th > 0:   # a blood-dark sky over the army
        cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, 0), (0, FLOOR)], [C((12, 8, 12), 0.6*th), C((30, 14, 18), 0.45*th)])))
        cv.drawCircle(120, FLOOR - 60, 700, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (120, FLOOR - 60), 700, [C(RED, 0.42*th), C(RED, 0.12*th), C(RED, 0)], [0, .45, 1])))
    giants(cv, tv, ta, q)
    hills(cv, u)
    near_slopes(cv, u, left=120, right=1010, h=110)

def soldier_list():
    rnd = random.Random(17); out = []
    for row, (yo, s, n, x0, x1) in enumerate(((-64, 0.55, 15, -160, 340), (-34, 0.68, 12, -140, 320), (0, 0.84, 10, -120, 300))):
        for i in range(n):
            out.append(dict(row=row, x=lerp(x0, x1, i/(n - 1)) + rnd.uniform(-10, 10), y=yo, s=s,
                            d=rnd.uniform(0, 0.9) + row*0.25, torch=(i % 4 == 1), ph=rnd.random()*6))
    return out
SOLDIERS = soldier_list()

def giants(cv, tv, ta, q):
    """The fear they spread: huge smoky shadows of the army looming over the sky. Faith shrinks them away."""
    th = threat(ta, q)
    shrink = ease(seg(ta, q['iman'], q['dome'] + 1.5))
    a = ease(seg(ta, q['army'] + 0.6, q['fear'] + 0.8)) * (1 - shrink) * th
    if a <= 0.01: return
    for j, (gx, ph) in enumerate(((60, 0.0), (300, 1.7), (-150, 3.1))):
        s = SC*(2.5 + 0.25*j)*(1 - 0.55*shrink)
        p = dict(STAND, torso=10 + 3*math.sin(tv*0.8 + ph), ua1=70, fa1=150, ua2=12, fa2=24, head=6)
        J = fig_joints(gx + 40*math.sin(tv*0.3 + ph), p, 1, s, 40)
        paint = stroke((8, 4, 8), 0.78*a, 24*s/SC); paint.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
        for (p0, p1) in J['segs']: cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint)
        hx, hy = J['head']
        hp = fill((8, 4, 8), 0.78*a); hp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
        cv.drawCircle(hx, hy, HR*s, hp)
        cv.drawCircle(hx + 8*s, hy - 3*s, 5*s, glow(RED, 0.8*a, 10)); cv.drawCircle(hx + 8*s, hy - 3*s, 2.2*s, fill((255, 120, 100), 0.9*a))

def army(cv, tv, ta, q):
    th = threat(ta, q)
    adv = 60*ease(seg(ta, q['fear'], q['fear'] + 2.5))
    cr = seg(ta, q['crumble'], q['gone'])
    for sd in SOLDIERS:
        ap = ease(seg(ta, q['army'] + sd['d'], q['army'] + sd['d'] + 1.1))
        if ap <= 0: continue
        my = seg(cr, sd['d']*0.35, sd['d']*0.35 + 0.6)                    # crumbles row by row
        if my >= 1: continue
        x = sd['x'] - 360*(1 - ap) + adv*(0.6 + 0.4*sd['row']/2)
        p = dict(walk((ta + sd['ph'])*4.0) if ap < 1 else STAND, torso=8, ua1=60, fa1=150, ua2=10, fa2=20)
        J = fig_joints(x, p, 1, SC*sd['s'], sd['y'])
        a = (1 - my)*min(1, ap*1.5)
        draw_fig(cv, J, DARK, a, 1, None, 1, 10*sd['s'] + 4)
        hx, hy = J['head']
        cv.drawCircle(hx + 5*sd['s'], hy - 2, 7*sd['s'], glow(RED, 0.9*a*th, 6)); cv.drawCircle(hx + 5*sd['s'], hy - 2, 2.6*sd['s'] + 0.6, fill((255, 120, 100), a))
        h1 = J['hands'][0]
        if sd['torch']:
            fl = 0.8 + 0.2*math.sin(tv*13 + sd['ph'])
            cv.drawCircle(h1[0], h1[1] - 14, 26*sd['s']*fl, glow((255, 150, 70), 0.75*a, 12)); cv.drawCircle(h1[0], h1[1] - 14, 6*sd['s'], fill((255, 214, 150), a))
        else:   # spear
            cv.drawLine(h1[0], h1[1] + 30*sd['s'], h1[0] + 10*sd['s'], h1[1] - 120*sd['s'], stroke((60, 48, 52), a, 4*sd['s'] + 1))
            cv.drawCircle(h1[0] + 10*sd['s'], h1[1] - 122*sd['s'], 4*sd['s'] + 1, fill((150, 70, 64), a))
        if my > 0: dissolve(cv, J, my, (110, 80, 80), seed=int(sd['x']) % 97)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world(ta, q); th = threat(ta, q)
    gdx = group_dx(ta, q)
    gx = sum(BX)/4 + gdx
    # camera: close on the walking group → wide for the army → follows them home
    walk_in = walk_x(ta, -0.8, 1.2, 230, 0)
    z, cx = 1.0, gx + walk_in - 30          # (no zoom-in: the long English line sits just above their heads)
    for (t0, t1, z1, c1) in ((q['point'] - 0.2, q['army'] + 1.6, 1.0, W/2), (q['iman'] - 0.3, q['iman'] + 2.5, 1.0, gx - 60),
                             (q['dome'] + 2.5, q['back'], 1.0, W/2), (q['back'] + 0.6, q['back'] + 3.6, 1.0, gx - 40)):
        v = ease(seg(ta, t0, t1)); z, cx = lerp(z, z1, v), lerp(cx, c1, v)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)
    army(cv, tv, ta, q)
    garden(cv, tv, 1.3*ease(seg(ta, q['w0'] + 2.0, q['stop'] + 2)), ox=gx, seed=21, n=90, spread=0.6, x0=-200, x1=W + 900)
    if ta > q['path']:
        pa = ease(seg(ta, q['path'], q['path'] + 2.5))
        path_light(cv, BX[0] + gdx - 40, BX[-1] + gdx + 60 + 900*pa, pa, col=(250, 214, 160))
    # dust storm rolling in from the army; it splits around the dome
    dome = ease(seg(ta, q['dome'], q['dome'] + 1.4)) * (1 - seg(ta, q['path'], q['path'] + 2))
    ds = seg(ta, q['fear'] + 0.5, q['fear'] + 2.5) * (1 - seg(ta, q['crumble'], q['gone']))
    if ds > 0:
        dust_storm(cv, tv, ds, y0=1020, y1=FLOOR, n=80, calm=(gx, 300*dome) if dome > 0.05 else None)
    # the scaremonger
    mx = walk_x(ta, q['warn'] - 0.6, q['warn'] + 0.9, -120, MSG_X)
    flee = seg(ta, q['flee'], q['flee'] + 2.2)
    mface = 1.0
    if ta < q['warn'] + 0.9:
        mp = run(mx*0.022)
    else:
        wave = math.sin(tv*9)
        mp = dict(STAND, torso=10, ua1=130 + 25*wave, fa1=170 + 30*wave, ua2=120 - 25*wave, fa2=160 - 30*wave)
        point = dict(STAND, torso=-4, head=-6, ua1=70, fa1=60, ua2=-95, fa2=-92)
        mp = blend(mp, point, seg(ta, q['point'], q['point'] + 0.4))
        cower = dict(CROUCH, torso=30, ua1=140, fa1=220, ua2=-80, fa2=-80, head=10)
        mp = blend(mp, cower, seg(ta, q['fear'], q['fear'] + 0.5))
    if flee > 0:
        mface = lerp(1.0, -1.0, ease(seg(flee, 0, 0.2)))
        mx = MSG_X - 620*ease(seg(flee, 0.15, 1.0))
        mp = run(mx*0.022)
    if flee < 1:
        figure(cv, mx, mp, mface, P['heed'], 1 - seg(flee, 0.8, 1), heart='hollow', width=11, glow_r=4)
    # the believers
    hearts = []
    for i, bx in enumerate(BX):
        x = bx + walk_in + gdx
        face = -1.0 if ta < q['back'] else lerp(-1.0, 1.0, ease(seg(ta, q['back'] + 0.1*i, q['back'] + 0.6 + 0.1*i)))
        if ta < 1.2:
            p = walk((x)*0.032)
        else:
            p = STAND
            p = blend(walk(bx*0.032), STAND, seg(ta, 1.2, 1.6))
            p = blend(p, dict(STAND, head=-8), seg(ta, q['army'] + 0.5, q['army'] + 1.2))             # they look at the army
            p = blend(p, dict(STAND, torso=-3, head=-4), seg(ta, q['iman'], q['iman'] + 0.8))         # stand straighter
            up = dict(HANDS_UP, torso=-4, ua1=158 + 3*math.sin(tv*1.5 + i), fa1=172, ua2=148 + 3*math.sin(tv*1.5 + i), fa2=166)   # hands straight up to the sky
            p = blend(p, up, seg(ta, q['hands'] + 0.08*i, q['hands'] + 0.9 + 0.08*i))
            p = blend(p, dict(STAND, ua1=26, fa1=140, head=-4), seg(ta, T[15], T[15] + 0.9))           # hand to chest on ونعم الوكيل
            if ta > q['back'] + 0.6:
                walking = seg(ta, q['back'] + 0.6, q['back'] + 1.0) * (1 - seg(ta, q['stop'] - 0.3, q['stop'] + 0.2))
                gift = dict(walk(x*0.034), ua1=40, fa1=95)
                p = blend(dict(STAND, ua1=40, fa1=95), gift, walking)
        hv = 0.35 + 0.65*seg(ta, q['iman'] + 0.1*i, q['iman'] + 0.8 + 0.1*i)
        J = figure(cv, x, p, face, P['main'] if i == 1 else P['group'], 1.0, s=SC*SCL[i], heart='light', heart_a=hv, width=12, glow_r=11 if i == 1 else 8)
        hearts.append(J)
        g = seg(ta, q['gifts'] + 0.15*i, q['gifts'] + 0.8 + 0.15*i)           # lights of نعمة in their hands
        if g > 0:
            hx, hy = J['hands'][0]
            light_orb(cv, hx + 6*face, hy - 14, g, r=7, col=(250, 214, 150), tv=tv + i)
    # فزادهم إيمانا: light links their hearts
    lk = seg(ta, q['iman'] + 0.4, q['iman'] + 1.4) * (1 - seg(ta, q['back'], q['back'] + 1))
    if lk > 0:
        for a, b in zip(hearts, hearts[1:]):
            cv.drawLine(a['heart'][0], a['heart'][1], b['heart'][0], b['heart'][1], glow_stroke(P['teal'], 0.8*lk, 5, 7))
            cv.drawLine(a['heart'][0], a['heart'][1], b['heart'][0], b['heart'][1], stroke((225, 250, 242), 0.8*lk, 1.6))
    # the dome of light over them
    if dome > 0:
        R = 285*ease(dome)
        arc = skia.Path(); arc.addArc(skia.Rect(gx - R, FLOOR - R, gx + R, FLOOR + R), 180, 180)
        cv.drawPath(arc, glow_stroke(P['teal'], 0.55*dome, 8, 14)); cv.drawPath(arc, stroke((225, 250, 242), 0.75*dome, 2.5))
        cv.drawCircle(gx, FLOOR, R, glow(P['teal'], 0.10*dome, 40))
    cv.restore()
