"""Ar-Ra'd 13:28 — ٱلَّذِينَ ءَامَنُوا۟ وَتَطْمَئِنُّ قُلُوبُهُم بِذِكْرِ ٱللَّهِ ۗ أَلَا بِذِكْرِ ٱللَّهِ تَطْمَئِنُّ ٱلْقُلُوبُ
Concept: late at night, kneeling under his own small storm, scrolling, with worried thoughts swirling around his head.
He puts the phone down, puts his hand on his heart and remembers Allah: each dhikr rises from his heart as a bead of
light and bursts one worry; at «ألا» the storm stops and the whole world turns to dawn — and on the hills, other
restless people's hearts light up too (القلوب: all hearts).
 hook (frame 1)   «أفكار لا تتوقف… وقلبٌ لا يهدأ؟» close on him scrolling under a rain cloud; pale worry bubbles swirl.
 الذين آمنوا      he leans forward and lays the phone face-down on the floor; its glow goes out.
 وتطمئن قلوبهم    he sits up and puts his hand on his heart — a small teal light wakes in it; the rain eases.
 بذكر الله         the camera pulls back; beads of light rise from his heart, each one bursts a worry; first light on the horizon.
 ألا              a ring of light spreads from his heart; the cloud melts away; the rain turns into falling light.
 بذكر الله تطمئن   the last worries burst; dawn spreads; a garden blooms out from where he kneels; trees grow.
 القلوب            on the hills, one by one, other people's grey hearts light up and they lift their heads.
 ending            he raises his hands in kneeling du'a in the dawn garden.
Words: 0 الذين 1 آمنوا 2 وتطمئن 3 قلوبهم 4 بذكر 5 الله 6 ألا 7 بذكر 8 الله 9 تطمئن 10 القلوب
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 5.0
END_CTA = 'أرسلها لشخص قلبه متعب الليلة'

YOU = 540
SLATE = (150, 168, 196)
CLOUD = (540, 880)
# worry bubbles: offset from his head (world px), icon
BUBBLES = [(-200, -70, 'scribble'), (205, -95, 'money'), (-120, -190, 'family'), (140, -215, 'scribble'), (-10, -120, 'scribble')]
# people on the far hills: x, pose when restless, pose when calm, face
OTHERS = [(250, dict(KNEEL_SAD), dict(KNEEL_REST, head=-12), 1),
          (375, dict(SLUMP), dict(STAND, head=-14), 1),
          (720, dict(SIT, torso=18, head=36), dict(SIT, torso=-2, head=-12), -1),
          (905, dict(STAND, ua1=120, fa1=258, head=20), dict(STAND, head=-14, ua1=10, fa1=6), -1)]

def plan(T):
    return dict(down=T[1] - 0.2, up=T[1] + 0.7, hand=T[2], cam0=T[3] - 0.4, cam1=T[5] + 0.4,
                pops=[T[4] + 0.3, T[4] + 1.2, T[5] + 0.2, T[7] + 0.1, T[8] + 0.1],
                ring=T[6], dawn0=T[7] - 0.4, dawn1=T[10] + 0.8, others=T[10] - 0.3, dua=T[10] + 0.9)

def dawn(ta, T, q):
    return 0.12 + 0.28*ease(seg(ta, T[4], T[5] + 0.6)) + 0.6*ease(seg(ta, q['dawn0'], q['dawn1']))

def storm(ta, T, q):
    return (1 - 0.35*ease(seg(ta, q['hand'], q['hand'] + 1.5))) * (1 - ease(seg(ta, q['ring'], q['ring'] + 1.6)))

def cam(ta, q):
    v = ease(seg(ta, q['cam0'], q['cam1']))
    return lerp(1.45, 1.0, v)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = dawn(ta, T, q); st = storm(ta, T, q)
    dawn_sky(cv, tv, u, sun_x=800, star_a=1.0)
    if u < 0.6: moon(cv, 150, 990, a=1 - seg(u, 0.3, 0.6))
    hills(cv, u)
    # other restless hearts on the far hills
    base, amp, f, ph = HILL_LAYERS[1][:4]
    for i, (x, p0, p1, face) in enumerate(OTHERS):
        y = _ridge_y(x)
        on = ease(seg(ta, q['others'] + 0.5*i, q['others'] + 0.5*i + 0.6))
        sway = 3*math.sin(tv*1.2 + i)*(1 - on)
        p = blend(dict(p0, head=p0.get('head', 0) + sway), p1, on)
        col = tuple(lerp(a, b, 0.45 + 0.55*u) for a, b in zip((52, 62, 84), SLATE))
        J = figure(cv, x, p, face, col, 0.9, s=SC*0.5, y=y - FLOOR, heart='hollow' if on < 0.05 else 'light', heart_a=on, width=11, glow_r=3)
        if on > 0: cv.drawCircle(*J['heart'], 6 + 40*on, glow(P['teal'], 0.6*on*(1 - seg(ta, q['others'] + 0.5*i + 0.6, q['others'] + 0.5*i + 1.6)) + 0.18*on, 12))
    near_slopes(cv, u, left=170, right=910, h=110)
    # his own storm: a dark cloud and rain over him only
    if st > 0.01:
        soft_cloud(cv, CLOUD[0], CLOUD[1] - 10, 1.6*st, 500, col=(110, 120, 146))
        dark_cloud(cv, CLOUD[0], CLOUD[1], 0.95*st, 460, tv)
        dark_cloud(cv, CLOUD[0] + 120, CLOUD[1] + 30, 0.7*st, 300, tv + 2)
        cv.save(); cv.clipRect(skia.Rect(300, CLOUD[1] + 30, 790, FLOOR))
        rain(cv, tv, a=st, n=60, x0=300, x1=800); cv.restore()
    lr = window(ta, q['ring'] + 0.4, q['dua'] + 1.5, 0.8)
    if lr > 0: light_rain(cv, tv, a=0.8*lr, n=60)

def _ridge_y(x):
    base, amp, f, ph = HILL_LAYERS[1][:4]
    return base - amp*(0.55 + 0.3*math.sin(x*f + ph) + 0.15*math.sin(x*f*2.3 + ph*1.7)) + 4

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); z = cam(ta, q); u = dawn(ta, T, q)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-YOU, -FLOOR)

    # the garden and trees bloom out from where he kneels
    gu = 1.3*ease(seg(ta, q['ring'] + 0.6, q['dawn1'] + 1.2))
    garden(cv, tv, gu, ox=YOU, seed=13, n=76, spread=0.6, x0=-200, x1=W + 200)
    for (x, d, sc) in ((60, 0.0, 0.8), (1035, 0.25, 0.7)):
        round_tree(cv, x, FLOOR, sc*ease(seg(gu, d + 0.2, d + 0.8)), leaf=(98, 168, 112))

    # "you"
    scroll = 6*math.sin(tv*11)*(1 - seg(ta, q['down'], q['down'] + 0.3))
    p = dict(KNEEL_REST, torso=20, head=30, ua1=34, fa1=118 + scroll, ua2=26, fa2=112)
    p = blend(p, dict(KNEEL_REST, torso=50, head=22, ua1=40, fa1=20, ua2=32, fa2=16), seg(ta, q['down'], q['down'] + 0.6))   # lays the phone down
    p = blend(p, dict(KNEEL_REST, torso=4, head=2), seg(ta, q['up'] - 0.1, q['up'] + 0.6))                                  # sits up
    breathe = 2*math.sin(tv*1.4)
    p = blend(p, dict(KNEEL_REST, torso=-2 + breathe*0.5, head=-6, ua1=-48, fa1=96), seg(ta, q['hand'], q['hand'] + 0.7))   # hand on his heart
    p = blend(p, dict(p, head=10 + 3*math.sin(tv*2.2)), seg(ta, T[4] - 0.2, T[4] + 0.4)*(1 - seg(ta, q['ring'] - 0.2, q['ring'] + 0.3)))  # dhikr: head lowered
    p = blend(p, dict(p, head=-16), seg(ta, q['ring'] - 0.2, q['ring'] + 0.5))                                             # ألا: looks up
    dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6), head=-6)
    p = blend(p, dua, seg(ta, q['dua'], q['dua'] + 1.0))
    ha = 0.25*seg(ta, q['hand'] + 0.2, q['hand'] + 0.9) + 0.35*seg(ta, T[4], T[5]) + 0.4*seg(ta, q['ring'], q['ring'] + 1.0)
    if ta > q['ring']:
        aura(cv, YOU - 160, YOU + 160, amount=0.5*seg(ta, q['ring'], q['ring'] + 1.5))
    J = figure(cv, YOU, p, 1, P['main'], 1.0, heart='hollow' if ha < 0.02 else 'light', heart_a=ha, width=12, glow_r=11)
    hx, hy = J['heart']; headx, heady = J['head']

    # the phone: glowing in his hands, then face-down on the floor
    pa = 1 - seg(ta, q['down'] + 0.5, q['down'] + 0.75)
    if pa > 0.01:
        h1 = J['hands'][0]
        lay = seg(ta, q['down'], q['down'] + 0.6)
        phone_glow(cv, tv, h1[0] + 4, lerp(h1[1] - 12, FLOOR - 16, lay), a=pa, s=0.26)
    if ta > q['down'] + 0.6:
        r = skia.RRect.MakeRectXY(skia.Rect(YOU + 112, FLOOR - 7, YOU + 154, FLOOR - 1), 3, 3)
        cv.drawRRect(r, fill((24, 22, 30), 1)); cv.drawRRect(r, stroke((70, 70, 84), 1, 1.5))

    # worry bubbles: restless around his head; each dhikr bead bursts one
    calm = ease(seg(ta, q['hand'], q['hand'] + 2.0))
    for i, (dx, dy, icon) in enumerate(BUBBLES):
        tp = q['pops'][i]
        jit = 1 - 0.6*calm
        bx = YOU + dx + 16*math.sin(tv*0.9 + i*1.3)*jit
        by = 1227 + dy + 12*math.cos(tv*1.1 + i*0.7)*jit
        pop = 1 - seg(ta, tp, tp + 0.22)
        grow = seg(tv, 0.0 + 0.12*i, 0.4 + 0.12*i) if tv < 1 else 1
        if pop > 0.01:
            thought_bubble(cv, tv*(1 - 0.5*calm), bx, by, headx, heady, 0.95, icon, pop=min(pop, max(grow, 0.6)), j=i, light=True)
        b = seg(ta, tp - 0.55, tp)                       # a bead of light rises from his heart to the bubble
        if 0 < b < 1:
            e = ease(b)
            light_orb(cv, lerp(hx, bx, e), lerp(hy, by, e) - 40*math.sin(math.pi*e), a=1.0, r=9, col=P['teal'], tv=tv)
        s = seg(ta, tp, tp + 0.7)                        # burst into small lights
        if 0 < s < 1:
            for m in range(10):
                ang = m*0.628 + i
                cv.drawCircle(bx + math.cos(ang)*70*s, by + math.sin(ang)*55*s, 3.2*(1 - s) + 0.5, fill((220, 255, 244), 1 - s))
            cv.drawCircle(bx, by, 30 + 60*s, glow_stroke(P['teal'], 0.6*(1 - s), 3, 8))

    # ألا: a ring of light spreads out from his heart
    rg = seg(ta, q['ring'], q['ring'] + 2.0)
    if 0 < rg < 1:
        cv.drawCircle(hx, hy, 20 + 1000*ease(rg), glow_stroke((236, 252, 244), 0.75*(1 - rg), 5, 12))
    cv.restore()

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('أفكار لا تتوقف…', 74, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 520, hk)
        draw_text_center(cv, text_image('وقلبٌ لا يهدأ؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 640, hk)

SFX = [(0.0, 'sfx/storm_fade.wav', 0.13)] + [(0.8 + t, 'sfx/pop.wav', 0.14) for t in (7.85, 8.75, 9.6, 11.95, 13.55)]
