"""Al-Kahf 18:45 — وَٱضْرِبْ لَهُم مَّثَلَ ٱلْحَيَوٰةِ ٱلدُّنْيَا كَمَآءٍ أَنزَلْنَٰهُ مِنَ ٱلسَّمَآءِ … وَكَانَ ٱللَّهُ عَلَىٰ كُلِّ شَىْءٍ مُّقْتَدِرًا
Concept (Ibn Kathir / al-Sa'di: the dunya blooms quickly like plants after rain, then dries into chaff the wind scatters):
he walks over dry, cracked ground under gathering clouds → rain → the whole world turns green (dawn, hills, garden,
fruit trees) and the dunya pile (gold, cash, a car) glitters beside him; he reaches for it → everything withers to dry
stalks → the wind blows the stalks and the pile away → «وكان الله على كل شيء مقتدرا»: the storm stops, a ray of light,
he goes down in sujood and rises into kneeling du'a. Opens the combined reel; the poem (al-Ilbiri) follows.
 hook (frame 1)            «الدنيا… كم تدوم؟» while he walks in.
 واضرب لهم مثل الحياة الدنيا  dry cracked ground, dark clouds gather.
 كماء أنزلناه من السماء      rain; he stops and looks up.
 فاختلط به نبات الأرض       the world turns to dawn, garden and trees grow; the pile fades in; he turns and reaches.
 فأصبح هشيما               withering: trees bare, flowers gone, dry stalks, sky goes grey.
 تذروه الرياح               dust storm; stalks and the pile are blown away; he shields his face.
 وكان الله على كل شيء مقتدرا  calm; light ray; sujood → kneeling du'a.
Words: 0 واضرب 1 لهم 2 مثل 3 الحياة 4 الدنيا 5 كماء 6 أنزلناه 7 من 8 السماء 9 فاختلط 10 به 11 نبات 12 الأرض
       13 فأصبح 14 هشيما 15 تذروه 16 الرياح 17 وكان 18 الله 19 على 20 كل 21 شيء 22 مقتدرا
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.6
FADE_IN = 0
TAIL = 2.2
FADE_OUT = 0          # the poem follows with a cross-fade (tools/poem_reel.py) — no dip to black
END_CTA = ' '
SFX = [(0.6 + 20.5, 'sfx/wind.wav', 0.10)]

YOU0, YOU = 250, 430
PILE_X = 870
TREES = [(150, 0.95, 0), (690, 0.8, 1)]
DRY = (176, 150, 104)

def plan(T):
    return dict(rain=T[5], bloom=T[9] - 0.2, pile=T[11], reach=T[12], wither=T[13], blow=T[15], calm=T[17] - 0.2,
                down=T[17] + 0.3, up=T[22])

def world(ta, q):
    g = ease(seg(ta, q['bloom'], q['bloom'] + 3.0))
    w = ease(seg(ta, q['wither'], q['wither'] + 2.0))
    return g, w

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); g, w = world(ta, q)
    calm = seg(ta, q['calm'], q['calm'] + 2.5)
    rainy = seg(ta, q['rain'] - 0.5, q['rain'] + 1.0)
    u = 0.62 - 0.3*rainy*(1 - g) + (0.38 + 0.3*rainy)*g - 0.55*w*g + 0.25*calm
    dawn_sky(cv, tv, clamp(u), sun_x=820, star_a=0.5)
    grey = 0.35*w*(1 - 0.6*calm) + 0.2*seg(ta, q['blow'], q['blow'] + 0.6)*(1 - calm)
    if grey > 0: cv.drawRect(skia.Rect(0, 0, W, FLOOR), fill((70, 70, 76), grey))
    hills(cv, clamp(0.25 + 0.75*g*(1 - 0.6*w)))
    near_slopes(cv, clamp(g*(1 - 0.8*w)))
    floor_line(cv)
    # dry cracked ground before the rain
    dry = 1 - g
    if dry > 0.02:
        rnd = random.Random(4)
        for i in range(12):
            x = rnd.uniform(40, W - 40); y = FLOOR + rnd.uniform(14, 90)
            p = skia.Path(); p.moveTo(x, y)
            for s_ in range(3): x += rnd.uniform(-34, 34); y += rnd.uniform(-6, 8); p.lineTo(x, y)
            cv.drawPath(p, stroke((96, 84, 70), 0.7*dry, 2))

def stalks(cv, tv, a, blow):
    """Dry broken stalks (هشيم) on the floor; blow 0→1 lifts them and scatters them to the left with the wind."""
    if a <= 0.01: return
    rnd = random.Random(12)
    for i in range(60):
        x = rnd.uniform(-20, W + 20); h = rnd.uniform(10, 28); ang = rnd.uniform(-0.6, 0.6)
        d = clamp((blow - rnd.uniform(0, 0.45))/0.55)
        if d > 0:
            x -= ease(d)*rnd.uniform(500, 1100); y = FLOOR - ease(d)*rnd.uniform(60, 420) + 20*math.sin(tv*6 + i)
            ang += d*rnd.uniform(4, 9)
        else: y = FLOOR
        aa = a*(1 - clamp(d*1.4 - 0.4))
        cv.drawLine(x, y, x + math.sin(ang)*h, y - math.cos(ang)*h, stroke(DRY, aa, 3.2))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); g, w = world(ta, q)
    blow = seg(ta, q['blow'], q['blow'] + 2.4)
    # trees: grow with the garden, wither, lose their crowns in the wind
    for (tx, ts, j) in TREES:
        s_ = ease(seg(ta, q['bloom'] + 0.3*j, q['bloom'] + 2.2 + 0.3*j))
        round_tree(cv, tx, FLOOR, ts*s_, 1.0, fruit=(236, 150, 120), fruit_a=(1 - w)*seg(ta, q['pile'], q['pile'] + 1), bare=clamp(w*0.85 + blow*0.15))
    garden(cv, tv, g*(1 - w), ox=YOU, n=50)
    stalks(cv, tv, w, blow)

    # the dunya pile: glitters during the bloom, then breaks into dust carried off by the wind
    pa = seg(ta, q['pile'], q['pile'] + 1.0)*(1 - seg(ta, q['blow'] + 0.3, q['blow'] + 1.6))*(1 - 0.35*w)
    dunya_pile(cv, tv, pa, cx=PILE_X, pull=seg(ta, q['reach'], q['reach'] + 0.8), car_on=True)
    bd = seg(ta, q['blow'] + 0.2, q['blow'] + 2.6)
    if 0 < bd < 1:
        rnd = random.Random(31)
        for i in range(70):
            x0, y0 = PILE_X + rnd.uniform(-130, 130), rnd.uniform(940, 1390)
            dd = clamp((bd - rnd.uniform(0, 0.4))/0.6)
            cv.drawCircle(x0 - ease(dd)*rnd.uniform(400, 900), y0 - ease(dd)*rnd.uniform(0, 160), 2.4, fill(P['gold'], 0.8*(1 - dd)*(dd > 0)))

    # rain
    ra = seg(ta, q['rain'], q['rain'] + 0.8)*(1 - seg(ta, q['bloom'] + 1.6, q['bloom'] + 3.0))
    rain(cv, tv, ra, n=110)
    for (cx_, cy_, j) in ((240, 990, 0), (620, 960, 1), (930, 1010, 2)):
        dark_cloud(cv, cx_, cy_, 0.85*seg(tv, 0, 1.2)*(1 - seg(ta, q['bloom'], q['bloom'] + 2.0)), w=300, tv=tv + j)
    # wind
    storm = seg(ta, q['blow'] - 0.2, q['blow'] + 0.5)*(1 - seg(ta, q['calm'], q['calm'] + 1.4))
    dust_storm(cv, tv, storm, y0=930, n=90)
    # guidance after the calm
    calm = seg(ta, q['calm'], q['calm'] + 1.6)
    side_ray(cv, YOU, calm, w=320, tv=tv)

    # "you"
    x = walk_x(tv, 0, q['rain'] + 0.6, YOU0, YOU)
    p = blend(walk(x*0.036), STAND, seg(ta, q['rain'] + 0.3, q['rain'] + 0.8))
    p = blend(p, dict(STAND, head=-24, ua1=40, fa1=60, ua2=30, fa2=50), seg(ta, q['rain'] + 0.5, q['rain'] + 1.3)*(1 - seg(ta, q['bloom'], q['bloom'] + 0.8)))  # looks up at the rain
    p = blend(p, dict(STAND, head=-6, ua1=24, fa1=40), seg(ta, q['bloom'] + 0.2, q['bloom'] + 1.2))                 # looks around at the green
    p = blend(p, dict(REACH, torso=10), seg(ta, q['reach'], q['reach'] + 0.9)*(1 - seg(ta, q['wither'] + 0.6, q['wither'] + 1.6)))
    p = blend(p, dict(STAND, torso=6, head=18, ua1=10, fa1=8, ua2=-6, fa2=0), seg(ta, q['wither'] + 0.6, q['wither'] + 1.6))   # stares at the withering
    shield = seg(ta, q['blow'], q['blow'] + 0.6)*(1 - seg(ta, q['calm'], q['calm'] + 0.7))
    p = blend(p, dict(STAND, torso=14, head=26, th1=8, th2=-12, ua1=100, fa1=165, ua2=82, fa2=140), shield)        # shields his face from the wind
    if ta >= q['down']:
        p = sujood_motion(ta, q['down'], q['up'], start=p)
    ha = 0.35 + 0.65*seg(ta, q['down'] + 1.6, q['up'] + 1.4)
    figure(cv, x, p, 1, P['main'], 1.0, heart='light', heart_a=ha, width=12, glow_r=11)
    if ta > q['up']: rising_light(cv, tv, YOU - 80, YOU + 80, seg(ta, q['up'], q['up'] + 1.2), base_y=1290)

def foreground(cv, k):
    hk = 1 - seg(k.tv, 2.2, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('الدنيا…', 74, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 980, hk)
        draw_text_center(cv, text_image('كم تدوم؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 1090, hk)
