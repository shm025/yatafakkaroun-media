"""As-Sajdah 32:16–17 — تَتَجَافَىٰ جُنُوبُهُمْ عَنِ ٱلْمَضَاجِعِ يَدْعُونَ رَبَّهُمْ خَوْفًۭا وَطَمَعًۭا وَمِمَّا رَزَقْنَٰهُمْ يُنفِقُونَ ۝
فَلَا تَعْلَمُ نَفْسٌۭ مَّآ أُخْفِىَ لَهُم مِّن قُرَّةِ أَعْيُنٍۢ جَزَآءًۢ بِمَا كَانُوا۟ يَعْمَلُونَ
Concept (Ibn Kathir / al-Sa'di: they leave their beds at night for prayer and du'a, in fear of His punishment and
hope for His mercy, and they spend; so no soul knows what delight is hidden for them — as they hid their night
prayer, their reward is hidden): a dark bedroom late at night. His phone lights up; he sits up, leaves the warm bed,
prays on his mat, raises his hands between fear and hope, and drops coins into a charity box. Then the room fades into
the night and a great closed door appears ahead of him, light leaking from every gap — what is behind it is never
shown — and as it blazes the whole world turns to dawn.
 hook (frame 1)   «لماذا يترك فراشه الدافئ؟» moonlit window, glowing phone, he is asleep under the blanket.
 تتجافى جنوبهم     he sits up and swings his legs off the bed.
 عن المضاجع        he stands and walks to his prayer mat.
 يدعون ربهم        sujood (held), then kneeling du'a.
 خوفا وطمعا        two lights circle above his hands — a cool one (fear) and a warm gold one (hope).
 ومما رزقناهم ينفقون he drops coins into a small charity box; it glows.
 فلا تعلم نفس      the room fades into the night; a great arched door appears ahead of him.
 ما أخفي لهم       light leaks around its edges and under it.
 من قرة أعين       rays burst through its gaps; the whole world turns to dawn. The door stays closed.
 جزاء بما كانوا يعملون  lights rise from his mat and the charity box and drift to the door; he raises his hands.
Words: 0 تتجافى 1 جنوبهم 2 عن 3 المضاجع 4 يدعون 5 ربهم 6 خوفا 7 وطمعا 8 ومما 9 رزقناهم 10 ينفقون 11 ۝ |
       12 فلا 13 تعلم 14 نفس 15 ما 16 أخفي 17 لهم 18 من 19 قرة 20 أعين 21 جزاء 22 بما 23 كانوا 24 يعملون 25 ۝
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.4
AYAH_JOIN = (0.12, 0.05)
END_CTA = 'أرسلها لشخص يذكّرك بقيام الليل'

BED = (50, 420)          # x range
BED_Y = 1322             # top of the mattress
HIP_LIE, HIP_EDGE = 245, 395
MAT = (455, 660)
X_PRAY = 520
BOX_X = 652
DOOR = dict(cx=830, w=230, h=390)
GOLD = (255, 214, 150)
WARM = (255, 226, 180)

def plan(T):
    return dict(situp0=T[0] + 0.4, situp1=T[1] + 0.25, swing1=T[2] + 0.05, stand0=T[2] + 0.05, stand1=T[3] + 0.2,
                walk1=T[4] - 0.6, sj=T[4] - 0.6, sj_up=T[6] + 0.15, fh0=T[7], fh1=T[8] + 0.8,
                give=T[8] + 0.4, coins=[T[9] - 0.2, T[9] + 0.6, T[9] + 1.4], room0=T[11] - 0.3, room1=T[12] + 0.8,
                door=T[12], leak=T[15], burst=T[19], dawn0=T[19] - 0.2, dawn1=T[21] + 1.0, deeds=T[21], look=T[19])

# ---------------- room ----------------
def room(cv, tv, a):
    cv.saveLayerAlpha(None, int(255*a))
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, FLOOR)], [C((10, 12, 24)), C((26, 30, 52))])))
    # window with the moon
    wx0, wx1, wy0, wy1 = 690, 930, 975, 1195
    cv.drawRect(skia.Rect(wx0, wy0, wx1, wy1), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, wy0), (0, wy1)], [C((18, 26, 60)), C((44, 50, 92))])))
    for i in range(14):
        sx, sy = wx0 + (i*53) % (wx1 - wx0), wy0 + 12 + (i*37) % 90
        cv.drawCircle(sx, sy, 1.6, fill((240, 244, 255), 0.5 + 0.4*math.sin(tv*2 + i)))
    cv.drawCircle(860, 1035, 70, glow((230, 236, 255), 0.35, 30)); cv.drawCircle(860, 1035, 30, fill((240, 242, 250), 1))
    for i in range(6):
        bx = wx0 + 10 + i*40; bh = 40 + (i*29) % 60
        cv.drawRect(skia.Rect(bx, wy1 - bh, bx + 32, wy1), fill((20, 22, 40), 1))
        cv.drawRect(skia.Rect(bx + 8, wy1 - bh + 10, bx + 14, wy1 - bh + 18), fill((255, 210, 140), 0.8))
    cv.drawRect(skia.Rect(wx0, wy0, wx1, wy1), stroke((90, 84, 110), 1, 8))
    cv.drawLine((wx0 + wx1)/2, wy0, (wx0 + wx1)/2, wy1, stroke((90, 84, 110), 1, 6))
    cv.drawRect(skia.Rect(wx0 - 8, wy1, wx1 + 8, wy1 + 12), fill((90, 84, 110), 1))
    # moonlight on the floor
    pp = skia.Path(); pp.moveTo(wx0, wy1); pp.lineTo(wx1, wy1); pp.lineTo(wx1 - 140, FLOOR); pp.lineTo(wx0 - 260, FLOOR); pp.close()
    cv.drawPath(pp, fill((200, 210, 255), 0.05))
    # floor
    cv.drawRect(skia.Rect(0, FLOOR - 30, W, FLOOR + 2), fill((46, 38, 44), 1))
    # night lamp on the wall
    cv.drawCircle(470, 1060, 90, glow((255, 200, 140), 0.25, 40)); cv.drawCircle(470, 1060, 12, fill((255, 214, 160), 0.9))
    cv.restore()

def bed(cv, a):
    if a <= 0.01: return
    x0, x1 = BED
    cv.drawRect(skia.Rect(x0 - 6, BED_Y + 30, x1 + 4, FLOOR - 4), fill((92, 64, 52), a))
    cv.drawRect(skia.Rect(x0 - 16, BED_Y - 70, x0, FLOOR - 4), fill((104, 74, 60), a))     # headboard
    mat = skia.RRect.MakeRectXY(skia.Rect(x0, BED_Y, x1, BED_Y + 32), 10, 10)
    cv.drawRRect(mat, fill((196, 200, 222), a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 10, BED_Y - 22, x0 + 96, BED_Y + 4), 12, 12), fill((232, 234, 246), a))  # pillow

def blanket(cv, ta, q, a):
    if a <= 0.01: return
    slide = ease(seg(ta, q['situp0'], q['situp1']))
    x0 = lerp(BED[0] + 110, BED[0] + 240, slide)
    p = skia.Path(); p.moveTo(x0, BED_Y + 4)
    p.cubicTo(x0 + 20, BED_Y - 34 + 20*slide, BED[1] - 40, BED_Y - 30 + 22*slide, BED[1] + 4, BED_Y + 2)
    p.lineTo(BED[1] + 10, BED_Y + 46); p.lineTo(x0 - 6, BED_Y + 46); p.close()
    cv.drawPath(p, fill((92, 110, 170), a))
    cv.drawPath(p, stroke((130, 150, 210), a, 2))

def prayer_mat(cv, a, glow_a=0.0):
    if a <= 0.01: return
    x0, x1 = MAT
    r = skia.Rect(x0, FLOOR - 10, x1, FLOOR + 2)
    cv.drawRect(r, fill((132, 40, 48), a))
    cv.drawRect(skia.Rect(x0 + 6, FLOOR - 8, x1 - 6, FLOOR - 1), stroke((220, 180, 110), a, 2))
    if glow_a > 0: cv.drawRect(r, glow(GOLD, 0.6*glow_a, 14))

def charity_box(cv, a, glow_a=0.0):
    if a <= 0.01: return
    x = BOX_X
    cv.drawRect(skia.Rect(x - 34, FLOOR - 62, x + 34, FLOOR), fill((70, 54, 48), a))                 # stool
    box = skia.RRect.MakeRectXY(skia.Rect(x - 26, FLOOR - 104, x + 26, FLOOR - 62), 5, 5)
    cv.drawRRect(box, fill((60, 120, 112), a)); cv.drawRRect(box, stroke((150, 220, 200), a, 2))
    cv.drawLine(x - 12, FLOOR - 104, x + 12, FLOOR - 104, stroke((20, 30, 30), a, 4))
    if glow_a > 0: cv.drawCircle(x, FLOOR - 84, 70, glow(P['teal'], 0.5*glow_a, 22))

def door(cv, tv, a, leak, burst):
    if a <= 0.01: return
    cx, w, h = DOOR['cx'], DOOR['w'], DOOR['h']
    x0, x1, y0 = cx - w/2, cx + w/2, FLOOR - h
    arch = skia.Path(); arch.moveTo(x0, FLOOR); arch.lineTo(x0, y0 + w/2)
    arch.arcTo(skia.Rect(x0, y0, x1, y0 + w), 180, 180, False); arch.lineTo(x1, FLOOR); arch.close()
    # light behind / around it
    L = leak + burst
    if L > 0:
        cv.drawPath(arch, glow(GOLD, min(1, 0.4*leak + 0.6*burst)*a, 30 + 40*burst))
        if burst > 0:
            cv.save(); cv.translate(cx, y0 + w*0.6)
            for i in range(14):
                ang = -170 + i*(160/13) + 3*math.sin(tv*0.8 + i)
                cv.save(); cv.rotate(ang)
                ray = skia.Path(); ray.moveTo(0, -6); ray.lineTo(900, -40); ray.lineTo(900, 40); ray.lineTo(0, 6); ray.close()
                cv.drawPath(ray, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                    [(0, 0), (900, 0)], [C(WARM, 0.32*burst*a), C(WARM, 0)])))
                cv.restore()
            cv.restore()
    # the door itself (stays closed)
    cv.drawPath(arch, fill((64, 40, 30), a))
    cv.drawPath(arch, stroke(_mixc((170, 130, 70), GOLD, L), a, 6))
    cv.drawLine(cx, y0 + 30, cx, FLOOR, stroke((40, 26, 20), a, 4))
    for sx in (-1, 1):
        for k in range(3):
            yy = y0 + w*0.55 + k*90
            cv.drawRect(skia.Rect(cx + sx*18 - (0 if sx > 0 else 70), yy, cx + sx*18 + (70 if sx > 0 else 0), yy + 62), stroke((110, 76, 54), a, 3))
    cv.drawCircle(cx - 16, FLOOR - 170, 6, fill(GOLD, a)); cv.drawCircle(cx + 16, FLOOR - 170, 6, fill(GOLD, a))
    if L > 0:      # light leaking through the gaps
        cv.drawLine(cx, y0 + 34, cx, FLOOR - 2, glow_stroke((255, 244, 210), min(1, L)*a, 2 + 2*burst, 6 + 10*burst))
        cv.drawLine(x0 + 4, FLOOR - 2, x1 - 4, FLOOR - 2, glow_stroke((255, 244, 210), min(1, L)*a, 3 + 3*burst, 8 + 12*burst))
        cv.drawPath(arch, glow_stroke((255, 240, 200), 0.7*min(1, L)*a, 3, 10))
        pool = skia.Path(); pool.moveTo(x0, FLOOR); pool.lineTo(x1, FLOOR); pool.lineTo(x1 + 220*min(1, L), FLOOR + 60); pool.lineTo(x0 - 420*min(1, L), FLOOR + 60); pool.close()
        cv.drawPath(pool, fill(WARM, 0.18*min(1, L)*a))

def _mixc(a, b, t):
    t = clamp(t); return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    u = ease(seg(ta, q['dawn0'], q['dawn1']))
    dawn_sky(cv, tv, u, sun_x=DOOR['cx'], star_a=1.0)
    hills(cv, u)
    ra = 1 - ease(seg(ta, q['room0'], q['room1']))
    if ra > 0.01: room(cv, tv, ra)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    ra = 1 - ease(seg(ta, q['room0'], q['room1']))
    garden(cv, tv, 1.2*ease(seg(ta, q['burst'] + 0.5, q['dawn1'] + 4)), ox=DOOR['cx'], seed=17, n=60, spread=0.6)
    leak = seg(ta, q['leak'], q['leak'] + 1.5)
    burst = ease(seg(ta, q['burst'], q['burst'] + 1.5))
    door(cv, tv, ease(seg(ta, q['door'], q['door'] + 1.2)), leak, burst)
    bed(cv, ra)
    prayer_mat(cv, max(ra, seg(ta, q['room1'], q['room1'] + 0.1)), glow_a=seg(ta, q['deeds'], q['deeds'] + 1))
    gv = seg(ta, q['coins'][0] + 0.4, q['coins'][0] + 1.0)
    charity_box(cv, max(ra, 1.0 if ta > q['room1'] else 0), glow_a=gv)

    # the phone by his pillow: lights up, then dims
    pa = 1 - seg(ta, q['situp1'], q['situp1'] + 0.6)
    if pa > 0.01:
        ring = 0.6 + 0.4*abs(math.sin(tv*6))
        phone_glow(cv, tv, BED[0] + 52, BED_Y - 30, a=pa*ring, s=0.26)
        if tv < 2.4:
            r = (tv*1.4) % 1
            cv.drawCircle(BED[0] + 52, BED_Y - 36, 20 + 40*r, stroke((255, 240, 220), 0.5*(1 - r)*pa, 2))

    # "you": asleep → sits up → legs off the bed → stands → walks to the mat → sujood → du'a → gives
    up = ease(seg(ta, q['situp0'], q['situp1']))
    sw = ease(seg(ta, q['situp1'], q['swing1']))
    st = ease(seg(ta, q['stand0'], q['stand1']))
    lie = dict(SIT, torso=-86, th1=90, sh1=90, th2=88, sh2=88, ua1=88, fa1=92, ua2=86, fa2=90, head=-4)
    sit_bed = dict(SIT, torso=0, th1=88, sh1=88, th2=86, sh2=86, head=-4, ua1=20, fa1=40)
    edge = dict(SIT, torso=2, head=-4)
    p = blend(blend(lie, sit_bed, up), edge, sw)
    tilt = 0
    x = lerp(HIP_LIE, HIP_EDGE, sw)
    if ta < q['stand0']:
        y = BED_Y - (FLOOR - p['hip']*SC)
    else:
        p = blend(edge, dict(STAND, head=-4), st)
        y = lerp(BED_Y - (FLOOR - edge['hip']*SC), 0, st)
        x = walk_x(ta, q['stand1'], q['walk1'], HIP_EDGE + 25*st, X_PRAY)
        if q['stand1'] < ta < q['walk1']:
            p = blend(p, walk(tv*5.0), window(ta, q['stand1'], q['walk1'], 0.15))
        if ta >= q['sj']:
            p = sujood_motion(ta, q['sj'], q['sj_up'], down=1.3, up=1.0, start=dict(STAND, head=-4))
            dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
            give = dict(KNEEL_REST, torso=16, head=10, ua1=78, fa1=86)
            g = max([window(ta, c - 0.35, c + 0.3, 0.2) for c in q['coins']])
            gw = seg(ta, q['give'], q['give'] + 0.5)*(1 - seg(ta, q['coins'][-1] + 0.4, q['coins'][-1] + 1.0))
            p = blend(p, blend(dict(KNEEL_REST, torso=10, head=6, ua1=60, fa1=70), give, g), gw)
            p = blend(p, dict(KNEEL_REST, head=-6), seg(ta, q['coins'][-1] + 0.4, q['coins'][-1] + 1.0)*(1 - seg(ta, q['look'], q['look'] + 0.5)))
            p = blend(p, dict(KNEEL_REST, head=-16), seg(ta, q['look'], q['look'] + 0.6))
            p = blend(p, dua, seg(ta, q['deeds'] + 0.6, q['deeds'] + 1.6))
    ha = 0.3 + 0.7*seg(ta, q['sj'] + 1.3, q['sj_up'])
    if ta > q['situp1']: blanket(cv, ta, q, ra)
    J = figure(cv, x, p, 1, P['main'], 1.0, y=y, tilt=tilt, heart='light', heart_a=ha, width=12, glow_r=11)
    if ta <= q['situp1']: blanket(cv, ta, q, ra)

    # fear and hope: two lights circling above his raised hands
    fh = window(ta, q['fh0'], q['fh1'], 0.4)
    if fh > 0:
        hx = (J['hands'][0][0] + J['hands'][1][0])/2; hy = min(J['hands'][0][1], J['hands'][1][1]) - 50
        for i, col in enumerate(((150, 186, 236), GOLD)):
            ang = tv*2.2 + i*math.pi
            ox, oy = hx + 34*math.cos(ang), hy + 14*math.sin(ang)
            cv.drawCircle(ox, oy, 26, glow(col, 0.6*fh, 12)); cv.drawCircle(ox, oy, 9, fill(col, fh))

    # coins into the charity box
    for c in q['coins']:
        e = seg(ta, c, c + 0.45)
        if 0 < e < 1:
            hx, hy = J['hands'][0]
            cx, cy = lerp(hx, BOX_X, e), lerp(hy, FLOOR - 104, e) - 30*math.sin(math.pi*e)
            cv.drawCircle(cx, cy, 8, fill((255, 210, 110), 1)); cv.drawCircle(cx, cy, 16, glow(GOLD, 0.6, 8))

    # جزاء بما كانوا يعملون: lights rise from the mat and the box and drift to the door
    dd = seg(ta, q['deeds'], q['deeds'] + 6)
    if dd > 0:
        rnd = random.Random(23)
        for i in range(22):
            t0 = rnd.uniform(0, 0.7); e = clamp((dd - t0)/0.3)
            if e <= 0 or e >= 1: continue
            sx0 = rnd.uniform(*MAT) if i % 2 else BOX_X + rnd.uniform(-20, 20)
            sy0 = FLOOR - (8 if i % 2 else 100)
            tx, ty = DOOR['cx'] + rnd.uniform(-60, 60), FLOOR - rnd.uniform(80, 300)
            ee = ease(e)
            px, py = lerp(sx0, tx, ee), lerp(sy0, ty, ee) - 120*math.sin(math.pi*ee)
            cv.drawCircle(px, py, 4, fill(GOLD, 1 - 0.6*ee)); cv.drawCircle(px, py, 11, glow(GOLD, 0.5*(1 - ee), 8))

def foreground(cv, k):
    tv = k.tv
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('لماذا يترك', 76, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('فراشه الدافئ؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)

SFX = [(0.7 + 10.85, 'sfx/coins.wav', 0.12)]
