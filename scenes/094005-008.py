"""Ash-Sharh 94:5–8 — فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ ٱلْعُسْرِ يُسْرًا ۝ فَإِذَا فَرَغْتَ فَٱنصَبْ ۝ وَإِلَىٰ رَبِّكَ فَٱرْغَب
Concept (v2):
 5–6  one long hardship: "you" kneels head-down in rain under a dark cloud. From the first يُسْرًا a faint light begins;
      through ayah 6 it keeps growing while the rain thins, and he slowly rises — fully standing in light by the second يُسْرًا.
 7    the sky is clear; he walks on, completing a row of duties (grey orbs turn to light and rise as he passes);
      on فَرَغْتَ he stops, and with فَٱنصَبْ he goes down slowly into sujood and stays there.
 8    he rises from sujood straight into kneeling du'a, hands raised to his Lord, as a beam opens above him.
Words: 0 فَإِنَّ 1 مَعَ 2 ٱلْعُسْرِ 3 يُسْرًا 4 ۝٥ | 5 إِنَّ 6 مَعَ 7 ٱلْعُسْرِ 8 يُسْرًا 9 ۝٦ |
       10 فَإِذَا 11 فَرَغْتَ 12 فَٱنصَبْ 13 ۝٧ | 14 وَإِلَىٰ 15 رَبِّكَ 16 فَٱرْغَب 17 ۝٨
"""
import math
from reelkit.kit import *

TIMING_OVERRIDES = {16: 14.20}   # فَٱرْغَب — energy dip 1.75 s after وَإِلَىٰ
X0, X1 = 300, 740
TASKS = [400, 510, 620, 730]

def _task(cv, x, done_t, ta, tv, j, show_t):
    q = seg(ta, done_t, done_t + 0.5)
    y = 1235 + 6*math.sin(tv*2 + j) - 520*seg(ta, done_t + 0.3, done_t + 3.0)**1.3
    a = seg(ta, show_t + 0.15*j, show_t + 0.6 + 0.15*j) * (1 - seg(ta, done_t + 2.2, done_t + 3.0))
    if a <= 0.01: return
    col = [lerp(c0, c1, q) for c0, c1 in zip(P['heed'], P['teal'])]
    cv.drawCircle(x, y, 14 + 10*q, glow(col, (0.25 + 0.4*q)*a, 12 + 8*q))
    cv.drawCircle(x, y, 9, fill(col if q < 0.9 else (235, 250, 245), 0.95*a))

def actors(cv, k):
    ta, tv, T, AY = k.ta, k.tv, k.T, k.AY
    e1, e2 = T[3], T[8]
    a7 = AY[2]['start']
    # ease grows slowly from the first يُسْرًا to just after the second
    ease = seg(ta, e1, e2 + 0.8)
    hard = (1 - ease) * seg(tv, 0, 0.6)
    dark_cloud(cv, X0 + 320*seg(ta, e2 - 1.0, e2 + 1.6), 830, a=hard, tv=tv)
    rain(cv, tv, a=hard, x0=X0-230, x1=X0+230, n=int(40 + 90*(1 - ease)))
    beam = ease * (1 - seg(ta, a7 + 1.0, a7 + 2.2))
    light_beam(cv, X0, beam, w=150 + 80*ease)
    rising_light(cv, tv, X0 - 160, X0 + 160, amount=beam*1.1)
    # ayah 7: duties completed while walking, then sujood
    walk_t0, walk_t1 = a7 + 0.2, T[11] + 0.55
    for j, tx in enumerate(TASKS):
        done = walk_t0 + (walk_t1 - walk_t0) * clamp((tx - 30 - X0) / (X1 - X0))
        _task(cv, tx, done, ta, tv, j, show_t=a7 - 0.6)
    su0 = walk_t1 + 0.15                        # finished (فَرَغْتَ) → go down with فَٱنصَبْ
    up0 = T[14] + 0.5                           # hold sujood, rise during وَإِلَىٰ رَبِّكَ
    b8 = seg(ta, up0 + 0.4, T[16] + 0.6)
    light_beam(cv, X1, b8*1.1, w=220)
    rising_light(cv, tv, X1 - 180, X1 + 180, amount=b8*1.3 + 0.4*window(ta, su0 + 1.6, up0 + 0.6, 0.5))
    aura(cv, X1 - 330, X1 + 330, b8 + 0.4*window(ta, su0 + 1.6, up0 + 0.6, 0.5))
    # "you"
    x, face = X0, 1
    if ta < walk_t0:
        p = blend(KNEEL_SAD, KNEEL_REST, seg(ta, e1 + 0.3, T[6]))       # slowly lifts his head through ayah 6
        p = blend(p, KNEEL_DUA, seg(ta, T[6], T[7]))
        p = blend(p, CROUCH, seg(ta, T[7], T[7] + 0.8))
        p = blend(p, STAND, seg(ta, T[7] + 0.8, e2 + 0.6))
    elif ta < walk_t1:
        x, p = walk_x(ta, walk_t0, walk_t1, X0, X1), walk(ta*5.4)
    elif ta < up0:
        x = X1
        p = to_sujood(ta, su0, dur=1.8) if ta >= su0 else STAND
    else:
        x = X1
        p = from_sujood(ta, up0, dur=1.6)                 # rise straight into kneeling du'a (like the profile picture)
    heart = 0.35 + 0.4*ease + 0.25*seg(ta, a7, su0 + 2.0) + 0.4*b8
    figure(cv, x, p, face, P['main'], heart='light', heart_a=min(1, heart), width=12, glow_r=12)
