"""Al-'Asr 103:1–3 — وَٱلْعَصْرِ ۝ إِنَّ ٱلْإِنسَٰنَ لَفِى خُسْرٍ ۝ إِلَّا ٱلَّذِينَ ءَامَنُوا۟ وَعَمِلُوا۟ ٱلصَّٰلِحَٰتِ وَتَوَاصَوْا۟ بِٱلْحَقِّ وَتَوَاصَوْا۟ بِٱلصَّبْرِ
Concept (Ibn Kathir / al-Sa'di: Allah swears by time; every person is in loss except those with the four qualities —
iman, righteous deeds, advising each other to the truth, and to patience): a giant hourglass between "you" and a friend,
both scrolling while the sun races across the sky and the sand runs out. At «إلا» time freezes, the world turns to
dawn, and from then on the sand that falls turns to gold: what is spent in good is kept, not lost.
 hook (frame 1)   «سنة أخرى تنتهي… أين ذهب وقتك؟» bright golden afternoon; calendar pages fly past; ticking clock.
 والعصر           the sun sweeps across the sky; the hourglass pours; an old man with a cane walks slowly behind.
 إن الإنسان لفي خسر  the sun sets; at «خسر» his phone crumbles into grey dust that the wind blows away.
 إلا              the falling sand freezes mid-air and glows; the ticking stops; a ring of light; dawn begins.
 الذين آمنوا       his heart lights up.
 وعملوا الصالحات   the old man stumbles to his knees; he steps over and helps him up — gold grains rise into the
                  hourglass and the falling sand turns gold.
 وتواصوا بالحق     he turns to his friend, still scrolling, and reaches out: a light flies to the friend's heart;
                  the friend lifts his head and puts the phone down.
 وتواصوا بالصبر    a rain cloud gathers over the friend and he slumps; "you" walk over, kneel beside him and put a hand
                  on his shoulder; the cloud melts; all three raise their hands in du'a in the dawn garden.
Words: 0 والعصر 1 ۝ | 2 إن 3 الإنسان 4 لفي 5 خسر 6 ۝ | 7 إلا 8 الذين 9 آمنوا 10 وعملوا 11 الصالحات 12 وتواصوا 13 بالحق
       14 وتواصوا 15 بالصبر 16 ۝
"""
import math, random
from reelkit.kit import *
from reelkit.kit import _mix

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.6
AYAH_JOIN = (0.12, 0.05)
END_CTA = 'أرسلها لصديق يذكّرك بالله'
SFX = [(0.0, 'sfx/ticks.wav', 0.12), (6.3, 'sfx/wind.wav', 0.14)]

SLATE = (150, 168, 196)
GOLD = (255, 206, 120)
SAND = (206, 184, 146)
ASH = (128, 126, 122)
HG = dict(cx=640, base=FLOOR, h=430, w=220)
X_YOU0, X_HELP, X_SIDE = 420, 365, 775
X_FRIEND = 890
X_OLD1 = 150

def plan(T):
    return dict(set1=T[5] + 1.0, crumble=T[5], freeze=T[7], heart=T[8], dawn0=T[7] + 0.3, dawn1=T[15] + 2.6,
                trip=T[10] - 0.1, step0=T[10] - 0.2, step1=T[10] + 0.4, reach=T[10] + 0.3, lift0=T[10] + 1.0, lift1=T[11] + 0.3,
                gold=T[10] + 0.9, call=T[12], orb0=T[12] + 0.3, orb1=T[13] + 0.2, wake=T[13] + 0.2,
                trial=T[14] - 0.3, walk0=T[14] + 0.1, walk1=T[14] + 1.5, kneel=T[14] + 1.5, shoulder=T[14] + 2.2,
                calm=T[15] + 0.8, dua=T[15] + 2.6)

def world(ta, q):
    """0 = deep dusk, 1 = bright. Sunset before «إلا», sunrise after."""
    down = 0.95 - 0.83*ease(seg(ta, -0.7, q['set1']))
    return down + 0.88*ease(seg(ta, q['dawn0'], q['dawn1']))

def _glass(cx, top, bottom, w):
    mid = (top + bottom)/2; hh = (bottom - top)/2; wb = w/2 - 10
    p = skia.Path(); p.moveTo(cx - wb, top)
    p.cubicTo(cx - wb, mid - 0.3*hh, cx - 8, mid - 0.18*hh, cx - 8, mid)
    p.cubicTo(cx - 8, mid + 0.18*hh, cx - wb, mid + 0.3*hh, cx - wb, bottom)
    p.lineTo(cx + wb, bottom)
    p.cubicTo(cx + wb, mid + 0.3*hh, cx + 8, mid + 0.18*hh, cx + 8, mid)
    p.cubicTo(cx + 8, mid - 0.18*hh, cx + wb, mid - 0.3*hh, cx + wb, top)
    p.close()
    return p, mid, wb

def hourglass(cv, tv, top_frac, grey, gold, stream, frozen, glow_a):
    """stream: 0 none, colour picked by stream_col; grey/gold: pile heights 0..1 of the lower bulb."""
    cx, base, h, w = HG['cx'], HG['base'], HG['h'], HG['w']
    top, bottom = base - h + 20, base - 20
    path, mid, wb = _glass(cx, top, bottom, w)
    hb = bottom - mid
    if glow_a > 0:
        cv.drawCircle(cx, bottom - 60, 260, glow(GOLD, 0.35*glow_a, 60))
    cv.drawPath(path, fill((200, 220, 240), 0.10))
    # upper sand
    cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True)
    ys = lerp(mid - 4, top + 14, top_frac)
    if top_frac > 0.01:
        sp = skia.Path(); sp.moveTo(cx - wb - 4, ys); sp.quadTo(cx, ys + 26*top_frac, cx + wb + 4, ys); sp.lineTo(cx + wb + 4, mid + 2); sp.lineTo(cx - wb - 4, mid + 2); sp.close()
        cv.drawPath(sp, fill(SAND, 1))
    # lower pile: gold layer above the grey layer
    def mound(L, col):
        if L <= 0.5: return
        mp = skia.Path(); mp.moveTo(cx - wb - 6, bottom + 2); mp.lineTo(cx - wb - 6, bottom - 0.55*L)
        mp.quadTo(cx, bottom - 1.25*L, cx + wb + 6, bottom - 0.55*L); mp.lineTo(cx + wb + 6, bottom + 2); mp.close()
        cv.drawPath(mp, fill(col, 1))
    Lg, Lt = grey*hb*0.75, (grey + gold)*hb*0.75
    mound(Lt, GOLD); mound(Lg, ASH)
    if gold > 0.01:
        cv.drawCircle(cx, bottom - 0.9*Lt, 40, glow(GOLD, 0.6, 20))
    cv.restore()
    # falling stream
    if stream:
        col, a = stream
        y0, y1 = mid, bottom - 0.9*Lt
        cv.drawLine(cx, y0, cx, y1, stroke(col, 0.85*a, 3))
        for i in range(7):
            u = (i/7) if frozen else ((tv*2.2 + i/7) % 1)
            cv.drawCircle(cx + 2*math.sin(i*2.1), lerp(y0, y1, u), 3.2, fill(col, a))
            if frozen: cv.drawCircle(cx, lerp(y0, y1, u), 9, glow((236, 252, 244), 0.6*a, 8))
    # glass and frame
    cv.drawPath(path, stroke((225, 238, 248), 0.6, 3))
    hl = skia.Path(); hl.moveTo(cx - wb + 16, top + 18); hl.quadTo(cx - wb + 10, top + 70, cx - 30, mid - 30)
    cv.drawPath(hl, stroke((255, 255, 255), 0.35, 4))
    wood = (128, 96, 70); edge = _mix(wood, GOLD, glow_a)
    for y in (top - 20, bottom):
        r = skia.RRect.MakeRectXY(skia.Rect(cx - wb - 26, y, cx + wb + 26, y + 20), 6, 6)
        cv.drawRRect(r, fill(edge, 1))
    for sx in (-1, 1):
        cv.drawLine(cx + sx*(wb + 16), top, cx + sx*(wb + 16), bottom, stroke(edge, 1, 6))

PAGES = [(i*0.42 + random.Random(i).uniform(0, 0.2), random.Random(i + 50).uniform(960, 1320), random.Random(i + 9).uniform(-1, 1)) for i in range(16)]

def calendar_pages(cv, tv, a_all):
    for (t0, y, r) in PAGES:
        u = (tv - t0)/1.7
        if not (0 < u < 1): continue
        x = lerp(W + 70, -90, u); yy = y + 40*math.sin(u*7 + r*3) - 60*u
        cv.save(); cv.translate(x, yy); cv.rotate(r*40 + 200*u*r); cv.scale(1, 0.75 + 0.25*math.cos(u*9 + r))
        cv.drawRect(skia.Rect(-22, -28, 22, 28), fill((246, 244, 238), 0.95*a_all))
        cv.drawRect(skia.Rect(-22, -28, 22, -15), fill((214, 84, 76), 0.95*a_all))
        for ly in (-4, 6, 16):
            cv.drawLine(-14, ly, 14, ly, stroke((170, 170, 176), 0.8*a_all, 2.5))
        cv.restore()

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world(ta, q)
    after = ta > q['freeze']
    sx = 1000 if after else lerp(880, 240, ease(seg(ta, -0.7, q['set1'])))
    dawn_sky(cv, tv, u, sun_x=sx, star_a=0.8)
    hills(cv, clamp(u))
    near_slopes(cv, clamp(u), left=150, right=930, h=110)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    calendar_pages(cv, tv, 1 - seg(ta, q['crumble'], q['crumble'] + 0.6))
    garden(cv, tv, 1.3*ease(seg(ta, q['kneel'], q['dua'] + 3.0)), ox=X_SIDE, seed=11, n=70, spread=0.6)

    # ---------- the hourglass ----------
    top_frac = lerp(0.6, 0.12, ease(seg(ta, -0.7, q['set1']))) - 0.08*seg(ta, q['freeze'], q['dua'] + 4)
    grey = lerp(0.18, 0.55, ease(seg(ta, -0.7, q['set1'])))
    gold = 0.32*ease(seg(ta, q['gold'], q['dua'] + 4))
    frozen = q['freeze'] < ta < q['freeze'] + 0.9
    if ta < q['freeze']: stream = ((176, 168, 152), 1)
    elif ta < q['gold']: stream = ((236, 252, 244), 1)
    else: stream = (GOLD, 1)
    hourglass(cv, tv, top_frac, grey, gold, stream, frozen, seg(ta, q['gold'], q['gold'] + 1.5))

    # ---------- the old man (slate) ----------
    ox = walk_x(ta, T[2], q['trip'], -90, X_OLD1)
    walking = 0 < ta - T[2] and ta < q['trip']
    po = dict(walk(tv*2.8), torso=22, head=16, ua1=30, fa1=34) if walking else dict(STAND, torso=20, head=16, ua1=30, fa1=34)
    fallen = dict(KNEEL_UP, torso=30, head=24, ua1=40, fa1=60, ua2=34, fa2=54)
    po = blend(po, fallen, seg(ta, q['trip'], q['trip'] + 0.35))
    po = blend(po, dict(CROUCH, torso=26, head=10, ua1=40, fa1=50), seg(ta, q['lift0'], q['lift0'] + 0.5))
    po = blend(po, dict(STAND, torso=8, head=-6, ua1=30, fa1=34), seg(ta, q['lift0'] + 0.5, q['lift1']))
    po = blend(po, dict(STAND, torso=4, head=-8, ua1=32, fa1=150, ua2=28, fa2=145), seg(ta, q['dua'] + 0.4, q['dua'] + 1.4))
    ha_old = seg(ta, q['lift1'], q['lift1'] + 0.6)
    Jo = figure(cv, ox, po, 1, SLATE, 1.0, s=SC*0.95, heart='hollow' if ha_old < 0.02 else 'light', heart_a=ha_old, width=11, glow_r=4)
    cane_a = 1 - seg(ta, q['dua'] + 0.2, q['dua'] + 0.6)
    if cane_a > 0:
        hx, hy = Jo['hands'][0]
        cv.drawLine(hx, hy, hx + 14, FLOOR, stroke((150, 120, 92), cane_a, 5))

    # ---------- the friend (slate), kneeling on the right, facing the sunrise ----------
    sc2 = 6*math.sin(tv*10)*(1 - seg(ta, q['wake'], q['wake'] + 0.3))
    pf = dict(KNEEL_REST, torso=20, head=30, ua1=34, fa1=118 + sc2, ua2=26, fa2=112)
    pf = blend(pf, dict(KNEEL_REST, torso=4, head=-8), seg(ta, q['wake'], q['wake'] + 0.7))
    pf = blend(pf, KNEEL_SAD, seg(ta, q['trial'] + 0.1, q['trial'] + 0.7))
    pf = blend(pf, dict(KNEEL_REST, torso=4, head=-6), seg(ta, q['calm'] + 0.2, q['calm'] + 1.0))
    pf = blend(pf, dict(KNEEL_DUA, head=-6, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['dua'] + 0.2, q['dua'] + 1.2))
    ha_f = seg(ta, q['orb1'] - 0.1, q['orb1'] + 0.5)*(1 - 0.5*window(ta, q['trial'] + 0.2, q['calm'] + 0.6, 0.4))
    Jf = figure(cv, X_FRIEND, pf, 1, SLATE, 1.0, heart='hollow' if ha_f < 0.02 else 'light', heart_a=ha_f, width=11, glow_r=4)
    pa_f = 1 - seg(ta, q['wake'] + 0.1, q['wake'] + 0.5)
    if pa_f > 0.01:
        h1 = Jf['hands'][0]; phone_glow(cv, tv, h1[0] + 4, h1[1] - 12, a=pa_f, s=0.24)

    # ---------- "you" ----------
    face = -1 if ta < q['call'] - 0.05 else 1
    scroll = 6*math.sin(tv*11)
    p = dict(STAND, torso=6, head=28, ua1=34, fa1=118 + scroll*(1 - seg(ta, q['crumble'], q['crumble'] + 0.2)), ua2=26, fa2=112)
    p = blend(p, dict(SLUMP, head=30), seg(ta, q['crumble'] + 0.4, q['crumble'] + 1.2))
    p = blend(p, dict(STAND, torso=-2, head=-14), seg(ta, q['freeze'], q['freeze'] + 0.6))
    x = walk_x(ta, q['step0'], q['step1'], X_YOU0, X_HELP)
    if q['step0'] < ta < q['step1']: p = blend(p, walk(tv*5.2), window(ta, q['step0'], q['step1'], 0.15))
    help_ = dict(CROUCH, torso=34, ua1=64, fa1=74, ua2=52, fa2=64, head=10)
    p = blend(p, help_, seg(ta, q['reach'], q['reach'] + 0.5))
    p = blend(p, dict(STAND, torso=8, ua1=60, fa1=66, ua2=20, fa2=30, head=0), seg(ta, q['lift0'], q['lift1']))
    p = blend(p, dict(STAND, head=-4), seg(ta, q['lift1'] + 0.3, q['call'] - 0.1))
    p = blend(p, dict(STAND, torso=4, ua1=95, fa1=110, head=-6), seg(ta, q['call'], q['call'] + 0.5))
    p = blend(p, dict(STAND, head=-4), seg(ta, q['orb1'] + 0.2, q['orb1'] + 0.7))
    x = walk_x(ta, q['walk0'], q['walk1'], x, X_SIDE)
    if q['walk0'] < ta < q['walk1']: p = blend(p, walk(tv*5.6), window(ta, q['walk0'], q['walk1'], 0.15))
    p = blend(p, CROUCH, seg(ta, q['kneel'], q['kneel'] + 0.35))
    p = blend(p, KNEEL_REST, seg(ta, q['kneel'] + 0.35, q['kneel'] + 0.8))
    p = blend(p, dict(KNEEL_REST, torso=10, ua1=80, fa1=76, head=2), seg(ta, q['shoulder'], q['shoulder'] + 0.6))
    p = blend(p, dict(KNEEL_DUA, head=-6, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['dua'], q['dua'] + 1.0))
    ha = 0.5*seg(ta, q['heart'], q['heart'] + 0.8) + 0.5*seg(ta, q['gold'], q['gold'] + 1.0)
    J = figure(cv, x, p, face, P['main'], 1.0, heart='hollow' if ha < 0.02 else 'light', heart_a=ha, width=12, glow_r=11)
    hx, hy = J['heart']

    # his phone, then it crumbles into grey dust blown away by the wind
    if ta < q['crumble'] + 0.05:
        h1 = J['hands'][0]; phone_glow(cv, tv, h1[0] - 4, h1[1] - 12, a=1, s=0.26)
    cr = seg(ta, q['crumble'], q['crumble'] + 1.4)
    if 0 < cr < 1:
        rnd = random.Random(5); h1 = J['hands'][0]
        for i in range(46):
            vx, vy = rnd.uniform(-620, -260), rnd.uniform(-120, 60)
            px0, py0 = h1[0] - 4 + rnd.uniform(-9, 9), h1[1] - 12 + rnd.uniform(-16, 16)
            cv.drawCircle(px0 + vx*cr, py0 + vy*cr + 80*cr*cr, 3*(1 - 0.5*cr), fill((150, 146, 140), (1 - cr)))

    # «إلا»: a ring of light
    rg = seg(ta, q['freeze'], q['freeze'] + 1.8)
    if 0 < rg < 1:
        cv.drawCircle(hx, hy, 20 + 900*ease(rg), glow_stroke((236, 252, 244), 0.7*(1 - rg), 5, 12))

    # the good deed: gold grains rise from the helping hands into the hourglass
    g = seg(ta, q['lift0'], q['lift0'] + 1.6)
    if 0 < g < 1:
        rnd = random.Random(8); sx0, sy0 = J['hands'][0]
        tx, ty = HG['cx'], FLOOR - HG['h']/2
        for i in range(14):
            d = i/14*0.5; e = ease(clamp((g - d)/0.5))
            if e <= 0 or e >= 1: continue
            px = lerp(sx0, tx, e) + rnd.uniform(-20, 20)*(1 - e)
            py = lerp(sy0, ty, e) - 120*math.sin(math.pi*e)
            cv.drawCircle(px, py, 4, fill(GOLD, 1)); cv.drawCircle(px, py, 10, glow(GOLD, 0.5, 8))

    # «وتواصوا بالحق»: a light flies from his hand to the friend's heart
    o = seg(ta, q['orb0'], q['orb1'])
    if 0 < o < 1:
        e = ease(o); sx0, sy0 = J['hands'][0]; fx, fy = Jf['heart']
        light_orb(cv, lerp(sx0, fx, e), lerp(sy0, fy, e) - 90*math.sin(math.pi*e), a=1, r=10, tv=tv)
    wk = seg(ta, q['orb1'], q['orb1'] + 0.9)
    if 0 < wk < 1:
        fx, fy = Jf['heart']; cv.drawCircle(fx, fy, 20 + 120*wk, glow_stroke(P['teal'], 0.7*(1 - wk), 4, 8))

    # «وتواصوا بالصبر»: a rain cloud over the friend, melting once he is comforted
    ra = seg(ta, q['trial'], q['trial'] + 0.6)*(1 - seg(ta, q['calm'], q['calm'] + 1.4))
    if ra > 0.01:
        dark_cloud(cv, X_FRIEND + 20, 1010, 0.95*ra, 300, tv)
        soft_cloud(cv, X_FRIEND + 20, 1000, 1.2*ra, 320, col=(110, 120, 146))
        cv.save(); cv.clipRect(skia.Rect(X_FRIEND - 110, 1030, X_FRIEND + 150, FLOOR))
        rain(cv, tv, a=ra, n=40, x0=X_FRIEND - 120, x1=X_FRIEND + 160); cv.restore()

def foreground(cv, k):
    tv = k.tv
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('سنة أخرى تنتهي…', 70, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 720, hk)
        draw_text_center(cv, text_image('أين ذهب وقتك؟', 92, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 830, hk)
