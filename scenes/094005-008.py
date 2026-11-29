"""Ash-Sharh 94:5–8 — فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ ٱلْعُسْرِ يُسْرًا ۝ فَإِذَا فَرَغْتَ فَٱنصَبْ ۝ وَإِلَىٰ رَبِّكَ فَٱرْغَب
Concept:
 5  "you" kneels head-down in rain under a dark cloud; on يُسْرًا a beam of light falls and he rises.
 6  the hardship returns heavier and he sinks again; on يُسْرًا the light returns faster and brighter (ease after ease).
 7  the rain clears; he walks on, completing a row of tasks (grey orbs turn to light and rise as he passes);
    on فَٱنصَبْ he turns straight to sujood.
 8  he rises with hands lifted to his Lord; a beam opens above him and light rises around him.
Words: 0 فَإِنَّ 1 مَعَ 2 ٱلْعُسْرِ 3 يُسْرًا 4 ۝٥ | 5 إِنَّ 6 مَعَ 7 ٱلْعُسْرِ 8 يُسْرًا 9 ۝٦ |
       10 فَإِذَا 11 فَرَغْتَ 12 فَٱنصَبْ 13 ۝٧ | 14 وَإِلَىٰ 15 رَبِّكَ 16 فَٱرْغَب 17 ۝٨
"""
import math
from reelkit.kit import *

X0, X1 = 300, 770                       # where hardship happens → where he ends up
TASKS = [400, 520, 640, 760]

def _task(cv, x, done_t, ta, tv, j):
    """A small grey 'duty' orb; when completed it turns to light and drifts up."""
    q = seg(ta, done_t, done_t + 0.5)
    y = 1235 + 6*math.sin(tv*2 + j) - 520*seg(ta, done_t + 0.3, done_t + 3.0)**1.3
    a = window(ta, -10, done_t + 3.0, 0.6) * seg(ta, 7.6, 8.4 + 0.15*j)
    if a <= 0.01: return
    col = [lerp(c0, c1, q) for c0, c1 in zip(P['heed'], P['teal'])]
    cv.drawCircle(x, y, 14 + 10*q, glow(col, (0.25 + 0.4*q)*a, 12 + 8*q))
    cv.drawCircle(x, y, 9, fill(col if q < 0.9 else (235, 250, 245), 0.95*a))

def actors(cv, k):
    ta, tv, T, AY = k.ta, k.tv, k.T, k.AY
    e1, e2 = T[3], T[8]                         # the two يُسْرًا
    a7, a8 = AY[2]['start'], AY[3]['start']
    # --- hardship: cloud + rain, returning heavier in ayah 6, gone in ayah 7
    hard = (1 - seg(ta, e1, e1 + 1.0)) + seg(ta, AY[1]['start'] - 0.1, T[7]) * 1.25
    hard = hard * (1 - seg(ta, e2, e2 + 0.7)) * (1 - seg(ta, a7 - 0.3, a7 + 0.3))
    cloud_x = X0 + 240*seg(ta, e1, e1 + 2.0) - 240*seg(ta, AY[1]['start'] - 0.2, T[6]) + 300*seg(ta, e2, e2 + 1.6)
    dark_cloud(cv, cloud_x, 830, a=min(1, hard)*seg(tv, 0, 0.6), w=360 + 80*seg(ta, AY[1]['start'], T[7]), tv=tv)
    rain(cv, tv, a=min(1, hard)*seg(tv, 0.2, 0.8), x0=X0-230, x1=X0+230, n=int(90 + 60*seg(ta, AY[1]['start'], T[7])))
    # --- ease: beam (second one faster, brighter)
    beam1 = seg(ta, e1, e1 + 0.9) * (1 - seg(ta, AY[1]['start'] - 0.2, T[6]))
    beam2 = seg(ta, e2, e2 + 0.45) * (1 - seg(ta, a7 + 0.2, a7 + 1.0))
    light_beam(cv, X0, max(beam1, beam2*1.25), w=180 + 60*beam2)
    rising_light(cv, tv, X0 - 160, X0 + 160, amount=max(beam1*0.8, beam2*1.2))
    # --- ayah 7: duties completed as he walks
    walk_t0, walk_t1 = a7 + 0.1, T[12] - 0.1
    for j, tx in enumerate(TASKS):
        done = walk_t0 + (walk_t1 - walk_t0) * (tx - 25 - X0) / (X1 - X0)
        _task(cv, tx, done, ta, tv, j)
    # --- ayah 8: beam above him, light rising
    b8 = seg(ta, T[14], T[15] + 0.4)
    light_beam(cv, X1, b8*1.1, w=220)
    rising_light(cv, tv, X1 - 180, X1 + 180, amount=b8*1.3)
    aura(cv, X1 - 330, X1 + 330, b8)
    # --- "you"
    x, face = X0, 1
    if ta < AY[1]['start'] - 0.2:
        p = blend(KNEEL_SAD, KNEEL_REST, seg(ta, e1 + 0.2, e1 + 0.9))
        p = blend(p, STAND, seg(ta, e1 + 0.9, e1 + 1.8))
    elif ta < e2:
        p = blend(STAND, SLUMP, seg(ta, AY[1]['start'] - 0.2, T[6]))
        p = blend(p, KNEEL_SAD, seg(ta, T[6], T[7] + 0.3))
    elif ta < walk_t0:
        p = blend(KNEEL_SAD, STAND, seg(ta, e2 + 0.1, e2 + 0.8))
    elif ta < walk_t1:
        x, p = walk_x(ta, walk_t0, walk_t1, X0, X1), walk(ta*6.0)
    else:
        x = X1
        p = blend(STAND, SUJOOD, seg(ta, walk_t1, T[12] + 0.9))
        p = blend(p, KNEEL_DUA, seg(ta, T[14] - 0.1, T[14] + 0.6))
        p = blend(p, STAND, seg(ta, T[14] + 0.6, T[15] + 0.1))
        p = blend(p, HANDS_UP, seg(ta, T[15] + 0.1, T[16] + 0.3))
    heart = 0.35 + 0.35*max(beam1, beam2) + 0.3*seg(ta, a7, T[12]) + 0.4*b8
    figure(cv, x, p, face, P['main'], heart='light', heart_a=min(1, heart), width=12, glow_r=12)

TIMING_OVERRIDES = {16: 14.63}           # فَٱرْغَب — from the recitation's energy dip at 1.8 s into ayah 8
