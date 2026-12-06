"""Al-Baqarah 2:155–157 — وَلَنَبْلُوَنَّكُم بِشَىْءٍ مِّنَ ٱلْخَوْفِ وَٱلْجُوعِ … إِنَّا لِلَّهِ وَإِنَّآ إِلَيْهِ رَٰجِعُونَ … وَأُو۟لَٰٓئِكَ هُمُ ٱلْمُهْتَدُونَ
Concept: a warm, full life is hit by trial after trial; he says «إنا لله وإنا إليه راجعون»; mercy turns the storm into dawn.
 frame 1        warm golden dusk, close and moving: "you" and a loved one walk in together; a fruit tree, bread, a little gold.
 ولنبلونكم بشيء  the world drains of colour, dark clouds roll in, wind and rain.
 الخوف          lightning; he crouches with his arms over his head.
 والجوع         the bread crumbles away; he bends, hand on his stomach.
 ونقص من الأموال  the gold is blown away by the wind.
 والأنفس        the loved one dissolves into rising light; he turns and reaches for them.
 والثمرات       the fruits fall and the tree withers.
 وبشر الصابرين   alone in the rain he sinks to his knees, but a faint teal glow holds around him.
 156            the camera comes close; at قالوا he lifts his head, hand on chest; إنا لله: his heart lights;
                وإنا إليه راجعون: hands raised in du'a, light rises from him.
 157            أولئك عليهم صلوات من ربهم ورحمة: the clouds part, light pours down, the rain turns to light, the whole world
                turns to dawn, the tree leafs again, flowers spread. وأولئك هم المهتدون: a path of light; he rises and walks on.
Words: 0 ولنبلونكم 1 بشيء 2 من 3 الخوف 4 والجوع 5 ونقص 6 من 7 الأموال 8 والأنفس 9 والثمرات 10 وبشر 11 الصابرين 12 ۝ |
       13 الذين 14 إذا 15 أصابتهم 16 مصيبة 17 قالوا 18 إنا 19 لله 20 وإنا 21 إليه 22 راجعون 23 ۝ |
       24 أولئك 25 عليهم 26 صلوات 27 من 28 ربهم 29 ورحمة 30 وأولئك 31 هم 32 المهتدون 33 ۝
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.6
AYAH_JOIN = (0.12, 0.05)
END_CTA = 'أرسلها لشخص فقد عزيزًا أو يمرّ بابتلاء'
SFX = [(1.6, 'sfx/storm.wav', 0.16), (6.0, 'sfx/boom.wav', 0.28), (26.4, 'sfx/boom.wav', 0.16)]

X_YOU, X_LOVED, X_GOLD, X_BREAD, X_TREE = 620, 485, 285, 385, 925
X_END = 720
FEAR = dict(CROUCH, torso=34, ua1=150, fa1=228, ua2=142, fa2=220, head=24)
HUNGER = dict(STAND, hip=97, torso=24, head=22, ua1=18, fa1=112, ua2=-4, fa2=4)
CHEST = dict(KNEEL_REST, torso=4, head=-6, ua1=24, fa1=142)
REACH_L = dict(REACH, torso=12)

def plan(T):
    return dict(storm0=T[0] + 0.2, storm1=T[3], fear=T[3], hunger=T[4], gold=T[5] + 0.4, loved=T[8], fruit=T[9],
                kneel=T[10] + 0.4, close=T[13], lift=T[17], heart=T[18], dua=T[20] + 0.2,
                part=T[24] + 0.3, w0=T[25], w1=T[29] + 1.5, path=T[30] + 0.3, stand=T[31] - 0.2, walk=T[32] + 0.4)

def world(ta, q):
    """0 = storm, 1 = dawn. Starts warm (0.8), drains to 0 at الخوف, rises to 1 with the mercy."""
    return lerp(lerp(0.8, 0.0, ease(seg(ta, q['storm0'], q['storm1']))), 1.0, ease(seg(ta, q['w0'], q['w1'])))

def stormy(ta, q):
    return ease(seg(ta, q['storm0'], q['storm1'] - 0.6)) * (1 - ease(seg(ta, q['part'], q['w1'])))

def flash(ta, T):
    f = 0
    for t0 in (T[3] - 0.05, T[16] + 0.2):
        f = max(f, seg(ta, t0, t0 + 0.06)*(1 - seg(ta, t0 + 0.1, t0 + 0.7)))
    return f

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world(ta, q); st = stormy(ta, q)
    dawn_sky(cv, tv, u, sun_x=860, star_a=0.0)
    # a dark storm lid over the sky
    if st > 0:
        cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, 0), (0, FLOOR)], [C((14, 16, 22), 0.75*st), C((24, 28, 36), 0.55*st)])))
    f = flash(ta, T)
    if f > 0:
        cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, 0), (0, FLOOR)], [C((200, 210, 235), 0.0), C((200, 210, 235), 0.38*f)])))
        bolt = skia.Path(); rnd = random.Random(int(ta) + 3); x, y = 150, 420; bolt.moveTo(x, y)
        while y < FLOOR - 200:
            x += rnd.uniform(-40, 40); y += rnd.uniform(50, 90); bolt.lineTo(x, y)
        cv.drawPath(bolt, glow_stroke((210, 220, 255), 0.8*f, 6, 8)); cv.drawPath(bolt, stroke((240, 244, 255), f, 2.5))
    hills(cv, u)
    near_slopes(cv, u, left=150, right=980, h=120)
    # clouds roll in from both sides, part again with the mercy
    for i, (cx, cy, w) in enumerate(((180, 470, 520), (560, 420, 600), (930, 480, 520), (380, 560, 460), (760, 580, 480))):
        side = -1 if cx < W/2 else 1
        off = (1 - ease(seg(ta, q['storm0'] + 0.2*i, q['storm1'] + 0.2*i)))*700*side + ease(seg(ta, q['part'], q['w1']))*800*side
        dark_cloud(cv, cx + off, cy, 0.95*min(1, st*1.4 + 0.0), w, tv)
    if st > 0:
        cv.save(); cv.clipRect(skia.Rect(0, 600, W, FLOOR))
        rain(cv, tv, a=st, n=120); cv.restore()
    lr = seg(ta, q['part'] + 0.5, q['w1'])
    if lr > 0: light_rain(cv, tv, a=lr, n=60)

def _gold(cv, tv, ta, q):
    g = seg(ta, q['gold'], q['gold'] + 1.6)
    rnd = random.Random(11)
    for j in range(9):
        bx = X_GOLD + rnd.uniform(-38, 38); by = FLOOR - 10 - (j % 3)*13 - rnd.uniform(0, 6)
        d = seg(g, j*0.06, 0.55 + j*0.05)
        x = bx - 520*d*d - 30*d; y = by - 140*d + 60*d*d + 8*math.sin(tv*9 + j)*d
        coin(cv, x, y, 14, 1 - d, tv, j)

def _bread(cv, ta, q, tv):
    a = 1.0
    cv.drawPath(_basket(), fill((120, 88, 60), a)); cv.drawPath(_basket(), stroke((170, 130, 90), a, 2))
    c = seg(ta, q['hunger'], q['hunger'] + 1.2)
    for j, (dx, r) in enumerate(((-22, 17), (0, 19), (22, 16))):
        cj = seg(c, j*0.15, 0.6 + j*0.15)
        if cj < 1:
            cv.drawOval(skia.Rect(X_BREAD + dx - r, FLOOR - 52 - r*0.6*(1 - cj), X_BREAD + dx + r, FLOOR - 52 + r*0.55),
                        fill((222, 170, 100), 1 - cj))
        if 0 < cj < 1:
            rnd = random.Random(40 + j)
            for kk in range(6):
                cv.drawCircle(X_BREAD + dx + rnd.uniform(-20, 20) - 60*cj, FLOOR - 50 + 40*cj*cj - rnd.uniform(0, 20)*cj, 2.2, fill((222, 170, 100), 1 - cj))

def _basket():
    p = skia.Path(); p.moveTo(X_BREAD - 46, FLOOR - 50); p.lineTo(X_BREAD + 46, FLOOR - 50); p.lineTo(X_BREAD + 34, FLOOR); p.lineTo(X_BREAD - 34, FLOOR); p.close()
    return p

FRUIT = (240, 150, 88)
def _tree(cv, ta, q, tv, u):
    fall = seg(ta, q['fruit'], q['fruit'] + 1.4)
    bare = ease(seg(ta, q['fruit'] + 0.3, q['fruit'] + 2.2)) * (1 - ease(seg(ta, q['w0'] + 1.0, q['w1'])))
    back = ease(seg(ta, T29(q), T29(q) + 2.0))
    s = 1.25
    round_tree(cv, X_TREE, FLOOR, s, leaf=(98, 168, 112), fruit=FRUIT if fall < 1 or back > 0 else None,
               fruit_a=(1 - fall) if back <= 0 else back, bare=bare)
    if 0 < fall < 1:                                             # fruits drop and roll away
        rnd = random.Random(int(X_TREE)); h = 190*s
        for kk in range(7):
            fx, fy = X_TREE + rnd.uniform(-.38, .38)*h, FLOOR - rnd.uniform(.8, 1.35)*h
            ff = seg(fall, kk*0.06, 0.5 + kk*0.06)
            y = lerp(fy, FLOOR - 7, ff*ff); x = fx + 40*ff
            cv.drawCircle(x, y, 7.5, fill(FRUIT, 1 - seg(fall, 0.7, 1)))
    if bare > 0 and bare < 1 and back <= 0:                        # leaves blowing off
        rnd = random.Random(5)
        for kk in range(16):
            lf = (bare*1.3 - kk*0.04)
            if 0 < lf < 1:
                cv.drawCircle(X_TREE + rnd.uniform(-90, 60) - 420*lf, FLOOR - 260 + 200*lf + 20*math.sin(tv*5 + kk), 4, fill((98, 168, 112), 1 - lf))

def T29(q): return q['w1'] - 1.5

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world(ta, q); st = stormy(ta, q)
    # camera: close on the pair → wide for the trials → close in 156 → wide for the mercy → follow the walk
    z, cx = 1.4, (walk_x(ta, -0.9, 0.3, X_YOU - 230, X_YOU) + walk_x(ta, -0.9, 0.3, X_LOVED - 230, X_LOVED))/2 + 20
    for (t0, t1, z1, c1) in ((0.2, 2.6, 1.0, W/2), (q['close'], q['close'] + 3.0, 1.32, X_YOU - 40),
                             (q['part'], q['part'] + 2.5, 1.0, W/2), (q['walk'], T[33] + 4.0, 1.0, W/2)):
        v = ease(seg(ta, t0, t1)); z, cx = lerp(z, z1, v), lerp(cx, c1, v)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)
    _tree(cv, ta, q, tv, u)
    _gold(cv, tv, ta, q)
    _bread(cv, ta, q, tv)
    garden(cv, tv, 1.3*ease(seg(ta, q['w0'] + 1.0, q['w1'] + 1.5)), ox=X_YOU, seed=12, n=56, spread=0.7, x0=-140, x1=W + 140)
    if ta >= q['path']:
        pa = ease(seg(ta, q['path'], q['path'] + 2.0))
        path_light(cv, X_YOU, lerp(X_YOU, W + 160, pa), pa, col=(250, 214, 160))
    # the loved one: walks in beside him, dissolves into light at الأنفس
    wx = walk_x(ta, -0.9, 0.3, X_LOVED - 230, X_LOVED)
    lp = blend(walk(wx*0.032), STAND, seg(ta, 0.1, 0.5))
    lp = blend(lp, dict(STAND, torso=10, head=14), seg(ta, q['fear'], q['fear'] + 0.5))
    J = fig_joints(wx, lp, 1, SC*0.9)
    dq = seg(ta, q['loved'] + 0.2, q['loved'] + 2.2)
    if dq < 1:
        draw_fig(cv, J, P['group'], 1 - seg(dq, 0, 0.35), 9, 'light', 0.6, 11)
        if dq > 0: dissolve(cv, J, dq, (230, 240, 236))
    if 0 < dq:
        rising_light(cv, tv, X_LOVED - 50, X_LOVED + 50, amount=1 - seg(ta, q['fruit'] + 1, q['kneel'] + 1), base_y=FLOOR - 40, col=(236, 244, 240))
    # "you"
    x = walk_x(ta, -0.9, 0.3, X_YOU - 230, X_YOU)
    face = 1.0
    p = blend(walk(x*0.032), STAND, seg(ta, 0.1, 0.5))
    p = blend(p, dict(STAND, head=-10), seg(ta, q['storm0'], q['storm0'] + 1.0))          # looks up at the sky
    p = blend(p, FEAR, seg(ta, q['fear'] - 0.1, q['fear'] + 0.35))
    p = blend(p, HUNGER, seg(ta, q['hunger'] + 0.1, q['hunger'] + 0.7))
    p = blend(p, dict(HUNGER, torso=14, head=8, ua2=40, fa2=60), seg(ta, q['gold'], q['gold'] + 0.6))   # reaches after the gold
    turn = ease(seg(ta, q['loved'] - 0.1, q['loved'] + 0.6))
    face = lerp(1.0, -1.0, turn) if ta < q['fruit'] + 0.2 else lerp(-1.0, 1.0, ease(seg(ta, q['fruit'] + 0.2, q['fruit'] + 0.9)))
    p = blend(p, REACH_L, seg(ta, q['loved'] + 0.3, q['loved'] + 0.9))
    p = blend(p, STAND, seg(ta, q['fruit'] + 0.2, q['fruit'] + 0.9))
    p = blend(p, KNEEL_SAD, seg(ta, q['kneel'], q['kneel'] + 1.4))
    p = blend(p, CHEST, seg(ta, q['lift'], q['lift'] + 1.2))
    dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
    p = blend(p, dua, seg(ta, q['dua'], q['dua'] + 1.0))
    p = blend(p, CROUCH, seg(ta, q['stand'], q['stand'] + 0.7))
    p = blend(p, STAND, seg(ta, q['stand'] + 0.6, q['stand'] + 1.3))
    if ta > q['walk']:                                               # walks on along the path, then stands in the light
        x = walk_x(ta, q['walk'], q['walk'] + 3.6, X_YOU, X_END)
        p = blend(STAND, walk(x*0.034), seg(ta, q['walk'], q['walk'] + 0.4) * (1 - seg(ta, q['walk'] + 3.3, q['walk'] + 3.8)))
    # أصابتهم مصيبة: a faint memory of the loved one appears beside him, then fades again
    mem = max(window(ta, T[15] - 0.2, T[16] + 1.6, 0.6), 0.0)
    if mem > 0:
        draw_fig(cv, fig_joints(X_LOVED, STAND, 1, SC*0.9), (236, 244, 240), 0.22*mem, 14, None, 1, 10)
    # إنا لله: light spreads out from his heart into a calm dome around him
    dome = ease(seg(ta, q['heart'], q['heart'] + 2.5)) * (1 - seg(ta, q['part'], q['w1']))
    if dome > 0:
        cv.drawCircle(x, FLOOR - 120, 120 + 160*dome, glow(P['teal'], 0.16*dome, 60))
    glow_a = 0.6*seg(ta, T[10], T[11]) * (1 - seg(ta, q['part'], q['w1']))           # بشر الصابرين: a faint glow holds around him
    if glow_a > 0: aura(cv, x - 140, x + 140, glow_a, y0=FLOOR - 330, y1=FLOOR + 40)
    ha = 0.3 + 0.7*seg(ta, q['heart'], q['heart'] + 0.8)
    figure(cv, x, p, face, P['main'], 1.0, heart='light', heart_a=ha, width=12, glow_r=11)
    if ta > q['dua']:
        rising_light(cv, tv, x - 60, x + 60, amount=seg(ta, q['dua'], q['dua'] + 1.5)*(1 - seg(ta, q['stand'], q['walk'])), base_y=FLOOR - 120)
    cv.restore()
    # mercy pours down on him when the clouds part (beam drawn in screen space, over his on-screen position)
    b = window(ta, q['part'], T[30], 1.2)
    if b > 0: light_beam(cv, W/2 + (x - cx)*z, b, w=260*z, col=(250, 226, 180))
