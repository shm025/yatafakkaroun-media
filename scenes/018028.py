"""Al-Kahf 18:28 — وَٱصْبِرْ نَفْسَكَ مَعَ ٱلَّذِينَ يَدْعُونَ رَبَّهُم …
Concept: a row of people in du'a (morning→evening sky). "You" (white) joins them, is tempted by worldly wealth
(gold, cash, car), half-rises, then returns. A heedless grey figure beckons, then follows a flickering desire-light
and scatters into nothing (فُرُطًا). The group's light grows.
Word indices: 0 وَٱصْبِرْ … 9 وَجْهَهُۥۖ | 10 وَلَا … 17 ٱلدُّنْيَاۖ | 18 وَلَا … 24 ذِكْرِنَا | 25 وَٱتَّبَعَ 26 هَوَىٰهُ 27 وَكَانَ 28 أَمْرُهُۥ 29 فُرُطًا
"""
import math
from reelkit.kit import *

TIMING_OVERRIDES = {}
GROUP_X = [110, 255, 400, 545]
MAIN_X = 715

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    u = clamp((ta - 0.3) / (T[10] - 0.6))            # sun crosses the sky during phrase 1 (بالغداة والعشي)
    hz = day_cycle_horizon(u) if ta < T[10] - 0.2 else P['night']
    sky(cv, hz); stars(cv, tv)
    if ta < T[10]:
        sun(cv, u, seg(ta, 0, 0.8) * (1 - seg(ta, T[10]-0.8, T[10])))
    else:
        moon(cv, a=seg(ta, T[10]-0.2, T[10]+1.0), horizon=hz)
    floor_line(cv)

def main_state(ta, T):
    t_turn = T[11] + 0.45                           # after "وَلَا تَعْدُ"
    if ta < 1.0: return 1200, STAND, -1
    if ta < 5.0: return walk_x(ta, 1.0, 5.0, 1200, MAIN_X), walk(ta*5.2), -1
    if ta < 6.2: return MAIN_X, blend(STAND, KNEEL_DUA, seg(ta, 5.0, 6.2)), -1
    p, face = KNEEL_DUA, -1.0
    if ta >= t_turn:
        p = blend(KNEEL_DUA, KNEEL_REST, seg(ta, t_turn, t_turn+0.6))
        face = lerp(-1, 1, seg(ta, t_turn, t_turn+0.8))
        p = blend(p, HALF, seg(ta, t_turn+0.8, t_turn+2.4))
        p = dict(p, torso=p['torso'] + 6*seg(ta, t_turn+2.4, t_turn+3.2))
        back = seg(ta, t_turn+3.6, t_turn+4.8)
        if back > 0: p = blend(p, KNEEL_REST, back)
        face = lerp(face, -1, seg(ta, t_turn+4.4, t_turn+5.2))
        p = blend(p, KNEEL_DUA, seg(ta, t_turn+5.2, t_turn+6.0))
    return MAIN_X, p, face

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    t_turn = T[11] + 0.45
    glow_amt = 0.35 + 0.4*seg(ta, T[8], T[9]+0.6) - 0.15*seg(ta, T[10], T[10]+1.4) + 0.45*seg(ta, T[27], T[29])
    aura(cv, 20, 820, glow_amt)
    rising_light(cv, tv, 90, 760, glow_amt)
    for i, gx in enumerate(GROUP_X):
        b = math.sin(tv*1.6 + i*1.3)
        figure(cv, gx, dict(KNEEL_DUA, torso=6+2*b, fa1=150+5*b, fa2=145+5*b), -1, P['group'], 0.82*seg(tv, 0, 0.8),
               s=SC*0.95, heart='light', heart_a=0.5+0.5*glow_amt)
    # زينة الحياة الدنيا
    ga = seg(ta, T[10]+0.25, T[10]+1.15) * (1 - 0.7*seg(ta, t_turn+5.0, t_turn+6.2)) * (1 - seg(ta, T[23], T[26]))
    pull = seg(ta, t_turn+1.0, t_turn+2.2) * (1 - seg(ta, t_turn+3.6, t_turn+4.6))
    dunya_pile(cv, tv, ga, cx=945, pull=pull)
    # you
    mx, mp, mf = main_state(ta, T)
    heart_main = 0.6 + 0.4*seg(ta, T[27], T[29]) - 0.3*pull
    figure(cv, mx, mp, mf, P['main'], heart='light', heart_a=heart_main, width=12, glow_r=12)
    # the heedless one
    tf = T[25]
    if ta >= T[18]:
        if ta < T[18] + 1.6:
            hx, hp, hf = walk_x(ta, T[18], T[18]+1.6, 1200, 870), walk(ta*5.2), -1
        elif ta < tf - 0.2:
            b = seg(ta, T[18]+1.6, T[18]+2.1)
            hx, hp, hf = 870, blend(STAND, beckon(tv), b), -1
        elif ta < tf + 0.4:
            hx, hp, hf = 870, blend(beckon(tv), STAND, seg(ta, tf-0.2, tf+0.4)), lerp(-1, 1, seg(ta, tf-0.2, tf+0.4))
        else:
            hx, hp, hf = 870 + (ta - tf - 0.4)*38, walk(ta*5.6), 1
        J = fig_joints(hx, hp, hf)
        q = seg(ta, T[27], T[27]+2.4)
        if q < 0.02: draw_fig(cv, J, P['heed'], 0.9, 6, heart='hollow')
        else: dissolve(cv, J, q)
    # هواه
    if ta > tf - 0.3:
        kk = ta - tf
        desire_wisp(cv, 950 + kk*38 + 30*math.sin(kk*2.3), 1110 + 50*math.sin(kk*3.1) + 20*math.sin(kk*7.7),
                    seg(ta, tf-0.3, tf+0.3)*(1 - seg(ta, T[28], T[29]+0.5)), tv)
