"""Al-Kahf 18:46 (Friday reel) — ٱلْمَالُ وَٱلْبَنُونَ زِينَةُ ٱلْحَيَوٰةِ ٱلدُّنْيَا ۖ وَٱلْبَٰقِيَٰتُ ٱلصَّٰلِحَٰتُ خَيْرٌ عِندَ رَبِّكَ ثَوَابًۭا وَخَيْرٌ أَمَلًۭا
Concept (Ibn Kathir / al-Sa'di: wealth and children are the adornment of this life and do not last for a person;
«الباقيات الصالحات» — سبحان الله، والحمد لله، ولا إله إلا الله، والله أكبر, and every good deed — remain and are better
in reward and better to hope for): a golden afternoon, "you" between a shining pile of gold and a car and your two
small children playing, under a garland of festive lights. Then days race past: the decorations go out one by one,
the gold dulls and blows away as dust, the children grow up — and the small lanterns of dhikr and good deeds that
"you" set down stay, multiply and shine. The grown children kneel beside you in du'a.
 hook (frame 1)   «اليوم الجمعة… هل قرأت سورة الكهف؟» bright golden afternoon, sparkling gold, children running;
                  then a reminder pill «اليوم الجمعة • لا تنسَ قراءة سورة الكهف» stays on screen until the end card.
 المال            he gestures proudly at the pile of gold bars, coins, cash and the car.
 والبنون           his two small children run and jump around him.
 زينة الحياة الدنيا everything glitters like ornaments under the garland of lights.
 والباقيات الصالحات he kneels; one by one he sets down small glowing lanterns (dhikr, good deeds). Days race past:
                  sun and stars cycle, the garland goes out, the gold fades into dust, the children grow up.
 خير عند ربك ثوابا  the lanterns stay and multiply, filling the place where the gold was.
 وخير أملا         the grown children kneel beside him; all raise their hands in du'a; light rises from the lanterns.
 ending           Jum'ah card: «اليوم الجمعة… لا تنسَ قراءة سورة الكهف» + «أضاء له من النور ما بين الجمعتين».
Words: 0 المال 1 والبنون 2 زينة 3 الحياة 4 الدنيا 5 والباقيات 6 الصالحات 7 خير 8 عند 9 ربك 10 ثوابا 11 وخير 12 أملا
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 6.4
END_CTA = 'أرسلها لمن تحب… واقرأ الكهف اليوم'

YOU = 470
KIDS = [(300, 0.6, 0.92), (165, 0.54, 0.86)]     # x, small scale, grown scale (× SC)
KID_COL = (236, 232, 222)
PILE_X = 880
WARM = (255, 214, 150)
LANTERNS = [560, 615, 670, 725]
MORE = [(790, 0), (850, 1), (910, 0), (970, 1), (1030, 0), (760, 1), (880, 1), (1000, 1)]

def plan(T):
    return dict(gest=T[0], kids=T[1], zeena=T[2], lapse0=T[5], lapse1=T[7] - 0.1, kneel=T[5] - 0.35,
                place=[T[5] + 0.15 + 0.4*i for i in range(4)], more=T[7] + 0.1, look=T[7],
                kidsk=T[9] - 0.2, dua=T[11], card=T[12] + 1.6)

def sky_u(ta, q):
    if ta < q['lapse0']: return 0.95
    if ta < q['lapse1']:
        s = (ta - q['lapse0'])/(q['lapse1'] - q['lapse0'])
        return 0.55 + 0.4*math.cos(2*math.pi*2*s)
    return 0.95 + 0.05*seg(ta, q['lapse1'], q['lapse1'] + 1)

def lantern(cv, x, y, s, a, tv, j=0):
    if a <= 0.01 or s <= 0.01: return
    fl = 0.85 + 0.15*math.sin(tv*5 + j*1.7)
    w, h = 22*s, 34*s
    cv.drawCircle(x, y - h*0.55, 46*s, glow(WARM, 0.5*a*fl, 18*s))
    body = skia.RRect.MakeRectXY(skia.Rect(x - w/2, y - h, x + w/2, y - 4*s), 5*s, 5*s)
    cv.drawRRect(body, fill((255, 236, 190), 0.9*a*fl))
    cv.drawRRect(body, stroke((150, 110, 60), a, 2*s))
    cap = skia.Path(); cap.moveTo(x - w/2 - 3*s, y - h); cap.lineTo(x, y - h - 12*s); cap.lineTo(x + w/2 + 3*s, y - h); cap.close()
    cv.drawPath(cap, fill((150, 110, 60), a))
    cv.drawRect(skia.Rect(x - w/2 - 2*s, y - 5*s, x + w/2 + 2*s, y), fill((150, 110, 60), a))
    cv.drawCircle(x, y - h - 15*s, 3*s, stroke((150, 110, 60), a, 1.5*s))

def garland(cv, tv, ta, q):
    p = skia.Path(); p.moveTo(-10, 905); p.quadTo(W/2, 985, W + 10, 895)
    cv.drawPath(p, stroke((60, 50, 50), 0.8, 2))
    for i in range(17):
        u = i/16; x = lerp(-10, W + 10, u)
        y = (1 - u)**2*905 + 2*(1 - u)*u*985 + u*u*895 + 9
        off = seg(ta, q['lapse0'] + 0.3 + i*0.09, q['lapse0'] + 0.45 + i*0.09)
        col = [(255, 214, 150), (255, 170, 160), (210, 240, 190), (190, 210, 255)][i % 4]
        a = (0.8 + 0.2*math.sin(tv*3 + i*1.3))*(1 - off)
        cv.drawCircle(x, y, 7, fill(_dull(col, off), 0.9))
        if a > 0.02: cv.drawCircle(x, y, 22, glow(col, 0.5*a, 14)); cv.drawCircle(x, y, 6, fill(col, a))

def _dull(col, k):
    g = (col[0] + col[1] + col[2])/3*0.45
    return tuple(int(lerp(c, g, k)) for c in col)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = sky_u(ta, q)
    if q['lapse0'] < ta < q['lapse1']:
        s = (ta - q['lapse0'])/(q['lapse1'] - q['lapse0'])
        sx = lerp(980, 120, (s*2) % 1)
    else:
        sx = 1000 if ta >= q['lapse1'] else 900
    dawn_sky(cv, tv, u, sun_x=sx, star_a=1.0)
    hills(cv, u)
    near_slopes(cv, u, left=140, right=940, h=100)
    garland(cv, tv, ta, q)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    garden(cv, tv, 1.2*ease(seg(ta, q['more'], q['card'] + 2)), ox=700, seed=21, n=60, spread=0.55)

    # the pile of gold and the car: shining, then dulling and blowing away as dust
    fade = ease(seg(ta, q['lapse0'] + 0.5, q['lapse1'] - 0.3))
    if fade < 1:
        dunya_pile(cv, tv, 1 - fade, cx=PILE_X, pull=0.0, car_on=True)
        if fade > 0:
            cv.drawRect(skia.Rect(PILE_X - 140, 900, PILE_X + 160, FLOOR), fill((110, 104, 100), 0.35*fade*(1 - fade)*4 if fade < 0.5 else 0.0))
    d = seg(ta, q['lapse0'] + 0.5, q['lapse1'] + 0.8)
    if 0 < d < 1:
        rnd = random.Random(14)
        for i in range(70):
            t0 = rnd.uniform(0, 0.6); e = clamp((d - t0)/0.4)
            if e <= 0 or e >= 1: continue
            x0, y0 = PILE_X + rnd.uniform(-130, 140), rnd.uniform(1080, 1390)
            cv.drawCircle(x0 + rnd.uniform(120, 320)*e, y0 - rnd.uniform(60, 260)*e, 3*(1 - 0.5*e), fill((176, 160, 130), 1 - e))

    # the lanterns of dhikr and good deeds: they stay, and multiply
    for i, x in enumerate(LANTERNS):
        g = ease(seg(ta, q['place'][i], q['place'][i] + 0.35))
        lantern(cv, x, FLOOR, 1.15*g, g, tv, i)
    for j, (x, back) in enumerate(MORE):
        g = ease(seg(ta, q['more'] + j*0.14, q['more'] + j*0.14 + 0.4))
        lantern(cv, x, FLOOR - (8 if back else 0), (0.95 if back else 1.15)*g, g, tv, j + 4)
    rise = seg(ta, q['dua'], q['card'] + 3)
    if rise > 0:
        rnd = random.Random(31)
        xs = LANTERNS + [m[0] for m in MORE]
        for i in range(40):
            x = xs[i % len(xs)] + rnd.uniform(-10, 10)
            yy = FLOOR - 40 - ((tv*0.25 + rnd.random()) % 1)*480
            cv.drawCircle(x + 8*math.sin(tv + i), yy, 2.6, fill(WARM, 0.8*rise*(1 - (FLOOR - 40 - yy)/480)))

    # the children: small and playing, then grown up, then kneeling in du'a
    grow = ease(seg(ta, q['lapse0'] + 0.3, q['lapse1']))
    for i, (kx, s0, s1) in enumerate(KIDS):
        s = lerp(s0, s1, grow)
        play = 1 - seg(ta, q['lapse0'], q['lapse0'] + 0.5)
        if i == 0:
            x = kx + 85*math.sin(tv*1.5)*play
            face = 1 if math.cos(tv*1.5) >= 0 or play < 0.5 else -1
            pk = blend(STAND, run(tv*8), play)
        else:
            x = kx
            face = 1
            hop = max(0, math.sin(tv*5))*play
            pk = dict(STAND, ua1=150*hop + 20, fa1=160*hop + 20, ua2=140*hop + 15, fa2=150*hop + 15)
        pk = blend(pk, dict(STAND, head=-6), seg(ta, q['lapse0'] + 0.2, q['lapse0'] + 0.8))
        pk = blend(pk, CROUCH, seg(ta, q['kidsk'] + 0.15*i, q['kidsk'] + 0.15*i + 0.35))
        pk = blend(pk, KNEEL_REST, seg(ta, q['kidsk'] + 0.15*i + 0.35, q['kidsk'] + 0.15*i + 0.8))
        pk = blend(pk, dict(KNEEL_DUA, head=-6, fa1=150 + 3*math.sin(tv*1.6 + i), fa2=145 + 3*math.sin(tv*1.6 + i)), seg(ta, q['dua'] + 0.15*i, q['dua'] + 0.15*i + 1.0))
        jump = 14*max(0, math.sin(tv*5))*play if i == 1 else 0
        figure(cv, x, pk, face, KID_COL, 1.0, s=SC*s, y=-jump, heart='light', heart_a=0.35 + 0.65*seg(ta, q['dua'], q['dua'] + 1), width=10, glow_r=6)

    # "you"
    p = dict(STAND, head=-4)
    p = blend(p, dict(STAND, head=-6, ua1=70, fa1=78), window(ta, q['gest'] - 0.1, q['kids'] - 0.2, 0.3))
    p = blend(p, dict(STAND, torso=-3, head=-12, ua1=30, fa1=20, ua2=26, fa2=18), seg(ta, q['zeena'] - 0.2, q['zeena'] + 0.5))
    p = blend(p, CROUCH, seg(ta, q['kneel'], q['kneel'] + 0.35))
    p = blend(p, KNEEL_REST, seg(ta, q['kneel'] + 0.35, q['kneel'] + 0.7))
    reach = max([window(ta, t - 0.25, t + 0.3, 0.15) for t in q['place']])
    p = blend(p, dict(KNEEL_REST, torso=26, head=14, ua1=62, fa1=46), reach)
    p = blend(p, dict(KNEEL_REST, head=6 + 3*math.sin(tv*2.2)), seg(ta, q['place'][-1] + 0.3, q['place'][-1] + 0.7)*(1 - seg(ta, q['look'], q['look'] + 0.6)))
    p = blend(p, dict(KNEEL_REST, head=-14), seg(ta, q['look'], q['look'] + 0.6))
    p = blend(p, dict(KNEEL_DUA, head=-6, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['dua'], q['dua'] + 1.0))
    figure(cv, YOU, p, 1, P['main'], 1.0, heart='light', heart_a=0.4 + 0.6*seg(ta, q['place'][0], q['look']), width=12, glow_r=11)

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    hk = 1 - seg(tv, 2.4, 3.2)
    if hk > 0:     # the Friday reminder is the very first thing on screen
        draw_text_center(cv, text_image('اليوم الجمعة…', 78, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('هل قرأت سورة الكهف؟', 92, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)
    # …and it stays on screen the whole time, until the Jum'ah card takes over
    ba = seg(tv, 2.6, 3.2)*(1 - seg(ta, q['card'] - 0.3, q['card'] + 0.3))
    if ba > 0:
        img = text_image('اليوم الجمعة • لا تنسَ قراءة سورة الكهف', 40, (255, 236, 200), font='Tajawal-Bold.ttf')
        bw = img.width()/2 + 46
        pill = skia.RRect.MakeRectXY(skia.Rect(W/2 - bw, 1448, W/2 + bw, 1512), 32, 32)
        cv.drawRRect(pill, fill((8, 12, 20), 0.82*ba))
        cv.drawRRect(pill, glow_stroke(P['teal'], 0.4*ba, 3, 8)); cv.drawRRect(pill, stroke(P['teal'], 0.8*ba, 2))
        draw_text_center(cv, img, W/2, 1480, ba)
    ca = seg(ta, q['card'], q['card'] + 0.8)
    if ca > 0:
        y0, y1 = 1450, 1668
        panel = skia.RRect.MakeRectXY(skia.Rect(90, y0, W - 90, y1), 34, 34)
        cv.drawRRect(panel, fill((8, 12, 20), 0.88*ca))
        cv.drawRRect(panel, glow_stroke(P['teal'], 0.45*ca, 3, 8)); cv.drawRRect(panel, stroke(P['teal'], 0.75*ca, 2))
        draw_text_center(cv, text_image('اليوم الجمعة', 58, (230, 250, 244)), W/2, y0 + 58, ca)
        draw_text_center(cv, text_image('لا تنسَ قراءة سورة الكهف', 48, (225, 232, 240)), W/2, y0 + 128, ca)
        draw_text_center(cv, text_image('«أضاء له من النور ما بين الجمعتين»', 32, (150, 205, 192)), W/2, y0 + 190, ca*seg(ta, q['card'] + 0.5, q['card'] + 1.2))
