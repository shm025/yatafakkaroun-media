"""Al-Baqarah 2:186 — وَإِذَا سَأَلَكَ عِبَادِى عَنِّى فَإِنِّى قَرِيبٌ …
Concept (hook first, turn early — from the 29 Nov performance check): from the very first frame "you" is walking alone
under a vast night sky, a hand shading his eyes, searching the far stars; on عني he stops and reaches up high, longing.
فإني قريب: a light kindles inside his own chest — he lowers his arms, puts a hand on his heart and looks down; it blooms
and a soft ring spreads from it (near, not far). أجيب دعوة الداع إذا دعان: he kneels and raises his hands; each du'a
rises as a little light and is answered at once — light returns into his heart. فليستجيبوا لي وليؤمنوا بي: he goes down
into sujood and stays; his heart glows brighter. لعلهم يرشدون: he rises into du'a and a path of light opens ahead of him.
Words: 0 وَإِذَا 1 سَأَلَكَ 2 عِبَادِى 3 عَنِّى 4 فَإِنِّى 5 قَرِيبٌۖ | 6 أُجِيبُ 7 دَعْوَةَ 8 ٱلدَّاعِ 9 إِذَا 10 دَعَانِۖ |
       11 فَلْيَسْتَجِيبُوا۟ 12 لِى 13 وَلْيُؤْمِنُوا۟ 14 بِى 15 لَعَلَّهُمْ 16 يَرْشُدُونَ
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {}
LEAD_IN = 0.3                     # straight in: the hook is on screen from the first frame
X0, X1 = 230, 500
STEP = 0.029

SEARCH_UP = dict(STAND, torso=-6, ua1=95, fa1=235, ua2=24, fa2=40, head=-28)      # hand shading the eyes, looking up
REACH_UP = dict(STAND, torso=-10, ua1=150, fa1=160, ua2=140, fa2=150, head=-30)    # reaching for the far sky
HAND_HEART = dict(STAND, torso=6, ua1=60, fa1=272, ua2=14, fa2=24, head=26)        # hand on the heart, looking down at it

def plan(T):
    return dict(t_stop=T[3] - 0.2, t_reach=T[3], t_near=T[4], t_bloom=T[5], t_kneel=T[6] - 0.5,
                t_sj=T[11] + 0.1, t_up=T[14] - 0.5, t_path=T[15])

def answers(T):
    """Each du'a (rises from the hands) and its answer (light back into the heart)."""
    return [T[7] - 0.2, T[8] + 0.1, T[10] - 0.1]

def you(ta, tv, T):
    q = plan(T)
    u = seg(ta, -0.3, q['t_stop'])
    x = lerp(X0, X1, 1 - (1 - u)**1.6)
    look = 10*math.sin(tv*1.3)
    p = blend(dict(SEARCH_UP, head=-28 + look), dict(walk((x - X0)*STEP), ua1=95, fa1=235, ua2=20, fa2=30, head=-24 + look),
              1 - seg(ta, q['t_stop'] - 0.4, q['t_stop']))
    p = blend(p, REACH_UP, seg(ta, q['t_reach'], q['t_reach'] + 0.7))
    p = blend(p, HAND_HEART, seg(ta, q['t_near'] + 0.1, q['t_near'] + 0.9))
    # kneel through a crouch, then du'a with hands raised
    p = blend(p, CROUCH, seg(ta, q['t_kneel'], q['t_kneel'] + 0.7))
    dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
    p = blend(p, dua, seg(ta, q['t_kneel'] + 0.6, q['t_kneel'] + 1.4))
    # فليستجيبوا لي: from kneeling into sujood (upright kneel → forehead down), hold, rise into du'a
    p = blend(p, KNEEL_UP, seg(ta, q['t_sj'], q['t_sj'] + 0.8))
    p = blend(p, SUJOOD, seg(ta, q['t_sj'] + 0.7, q['t_sj'] + 2.0))
    if ta >= q['t_up']:
        p = from_sujood(ta, q['t_up'], dur=1.8)
        p = blend(p, dua, seg(ta, q['t_up'] + 1.0, q['t_up'] + 1.8))
    return x, p

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    sky(cv)
    far = 1 - 0.5*seg(ta, q['t_near'], q['t_bloom'] + 1.0)       # the far sky matters less once he finds Him near
    stars(cv, tv, a=0.8*far + 0.2)
    rnd = random.Random(3)
    for j in range(90):                                            # a vast, distant sky he is searching
        u, v, ph = rnd.random(), rnd.random(), rnd.uniform(0, 6.28)
        cv.drawCircle(u*W, 90 + v*820, rnd.uniform(0.7, 1.8), fill((215, 225, 240), far*(0.3 + 0.25*math.sin(tv*1.2 + ph))))
    moon(cv, x=880, y=980, a=0.7*far)
    floor_line(cv)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    x, p = you(ta, tv, T)
    near = seg(ta, q['t_near'], q['t_near'] + 0.6)
    bloom = seg(ta, q['t_bloom'], q['t_bloom'] + 0.8)
    ans = sum(window(ta, t + 1.2, t + 2.0, 0.3) for t in answers(T))
    sj = window(ta, q['t_sj'] + 1.6, q['t_up'] + 0.6, 0.6)
    heart_a = 0.05 + 0.45*near + 0.25*bloom + 0.15*min(1, ans) + 0.2*sj + 0.2*seg(ta, q['t_path'], q['t_path'] + 1.5)
    # لعلهم يرشدون — a path of light opens ahead
    pu = ease(seg(ta, q['t_path'], q['t_path'] + 2.2))
    if pu > 0:
        path_light(cv, x + 60, lerp(x + 60, W - 30, pu), pu)
        rising_light(cv, tv, x + 80, lerp(x + 80, W - 40, pu), amount=1.1*pu)
        aura(cv, x, W, 0.6*pu)
    aura(cv, x - 260, x + 260, 0.5*bloom + 0.3*sj + 0.4*pu)
    J = figure(cv, x, p, 1, P['main'], heart='light', heart_a=min(1, heart_a), width=12, glow_r=12)
    hx, hy = J['heart']
    # فإني قريب — the light is right here, inside; a ring spreads from it
    if near > 0:
        cv.drawCircle(hx, hy, 10 + 26*near, glow(P['teal'], 0.55*near, 14))
    for r0 in (0.0, 0.5):
        rr = seg(ta, q['t_bloom'] + r0, q['t_bloom'] + r0 + 1.8)
        if 0 < rr < 1:
            cv.drawCircle(hx, hy, 20 + 260*rr, stroke(P['teal'], 0.6*(1 - rr), 3))
    # أجيب دعوة الداع إذا دعان — each du'a rises and is answered at once
    hand = J['hands'][0]
    for j, t in enumerate(answers(T)):
        up = seg(ta, t, t + 1.0)
        if 0 < up < 1:
            light_orb(cv, hand[0] + 6*math.sin(tv*3 + j), hand[1] - 230*ease(up), a=min(1, 0.4 + up), r=13, tv=tv)
        back = seg(ta, t + 1.0, t + 1.6)
        if 0 < back < 1:
            sx, sy = hand[0], hand[1] - 230
            bx, by = lerp(sx, hx, ease(back)), lerp(sy, hy, ease(back))
            cv.drawCircle(bx, by, 22, glow(P['teal'], 0.9, 14))
            cv.drawCircle(bx, by, 7, fill((235, 250, 245), 1))
        flash = seg(ta, t + 1.55, t + 2.1)
        if 0 < flash < 1:
            cv.drawCircle(hx, hy, 14 + 70*flash, stroke(P['teal'], 0.8*(1 - flash), 3))
