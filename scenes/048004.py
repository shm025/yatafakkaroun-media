"""Al-Fath 48:4 — هُوَ ٱلَّذِىٓ أَنزَلَ ٱلسَّكِينَةَ فِى قُلُوبِ ٱلْمُؤْمِنِينَ …
Recitation: audio/048004.mp3 (supplied by Salim).
Concept (Salim's scenario, v5):
 intro (before the recitation)  six people stand in a dust storm, all lost and suffering, both hands on their heads.
        A thought bubble pops up above each one with a restless tangled scribble inside — a crowded mind.
        Sound: harsh, building noise that snaps off just before the recitation (no music).
 هو الذي أنزل      the recitation starts. Two of them are believers (white), four are grey.
 السكينة           only the two believers stop and raise their hands in du'a.
 في قلوب المؤمنين  a light comes down into each believer's heart — his thought bubble bursts and is gone; they kneel
                   in du'a, and the storm stills only around them. The grey ones keep their worries.
 ليزدادوا إيمانا…  their hearts grow a second ring of light.
 ولله جنود…        the sky above them opens (stars, calm clouds, distant rain).
 وكان الله عليما حكيما  the grey ones stop, turn towards the believers and wonder (hand to the chin): how are they so calm?
Words: 0 هُوَ 1 ٱلَّذِىٓ 2 أَنزَلَ 3 ٱلسَّكِينَةَ 4 فِى 5 قُلُوبِ 6 ٱلْمُؤْمِنِينَ 7 لِيَزْدَادُوٓا۟ 8 إِيمَٰنًا 9 مَّعَ 10 إِيمَٰنِهِمْۗ |
       11 وَلِلَّهِ 12 جُنُودُ 13 ٱلسَّمَٰوَٰتِ 14 وَٱلْأَرْضِۚ | 15 وَكَانَ 16 ٱللَّهُ 17 عَلِيمًا 18 حَكِيمًا
"""
import math, random
from reelkit.kit import *

AUDIO_FILES = {4: 'audio/048004.mp3'}
TIMING_OVERRIDES = {}
LEAD_IN = 4.2                                  # people + their worries before the recitation starts

XS = [100, 275, 455, 635, 810, 985]
BEL = (2, 3)                                   # the two believers (white)
CX = (XS[2] + XS[3]) / 2

POP_ORDER = [1, 4, 2, 0, 5, 3]
POP_TV = {i: 0.5 + 0.5*r for r, i in enumerate(POP_ORDER)}           # video seconds each bubble appears

# harsh, building noise for the crowded minds; it snaps off just before the recitation (no music)
SFX = [(0.0, 'sfx/noise.wav', 0.8)] + [(POP_TV[i], 'sfx/pop.wav', 0.18) for i in POP_ORDER]

SUFFER = dict(STAND, torso=8, ua1=120, fa1=258, ua2=114, fa2=252, head=14)     # holding the head in both hands
THINK = dict(STAND, torso=-3, ua1=70, fa1=225, ua2=8, fa2=12, head=-10)         # hand to the chin, looking: how are they so calm?

def heart_time(b, T): return T[5] - 0.3 if b == BEL[0] else T[6] - 0.1

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    sky(cv, [lerp(a, b, 0.4) for a, b in zip(P['night'], (58, 50, 46))])
    js = seg(ta, T[11], T[13] + 0.6)
    stars(cv, tv, a=0.4 + 0.6*js)
    if js > 0:                                       # the sky opens above the believers
        rnd = random.Random(9)
        for j in range(120):
            u, v, ph = rnd.random(), rnd.random(), rnd.uniform(0, 6.28)
            x = CX + (u - 0.5)*900
            cv.drawCircle(x, 80 + v*1000, rnd.uniform(0.8, 2.0), fill((225, 235, 245), js*(0.35 + 0.3*math.sin(tv*1.5 + ph))))
        for j, (y, w, sp) in enumerate(((1010, 300, 20), (930, 220, 26))):
            x = (CX - 450 + (ta - T[11])*sp + j*380) % 900 + CX - 450
            soft_cloud(cv, x, y, js, w)
        rain(cv, tv, a=0.6*js*(1 - seg(ta, T[16], T[18] + 1)), x0=CX + 170, x1=CX + 330, n=24)
    floor_line(cv)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    js = seg(ta, T[11], T[13] + 0.6)
    # ---- the storm, still only around the believers ----
    pa = seg(tv, 0, 0.6)
    calm_r = 330*seg(ta, heart_time(BEL[0], T), T[7])
    dust_storm(cv, tv, a=pa*(1 - 0.25*seg(ta, T[15], T[18])), calm=(CX, calm_r))
    aura(cv, CX - calm_r*1.1, CX + calm_r*1.1, 0.8*seg(ta, heart_time(BEL[0], T), T[7]) + 0.4*js)
    rising_light(cv, tv, CX - 200, CX + 200, amount=0.5*seg(ta, T[7], T[10]) + 0.5*js, base_y=1380)
    # ---- the people ----
    for i, x0 in enumerate(XS):
        b = i in BEL
        decay = (1 - seg(ta, T[3] - 0.6, T[3] - 0.1)) if b else (1 - seg(ta, T[15] - 0.3, T[15] + 0.5))
        amp, wk = 22 + 6*(i % 3), 0.5 + 0.06*(i % 4)
        off = amp*math.sin(tv*wk + i*1.7)*decay
        v = amp*wk*math.cos(tv*wk + i*1.7)*decay
        x = x0 + off
        sway = math.sin(tv*2.2 + i*1.1)
        go = dict(walk(off*0.09), torso=10, ua1=120, fa1=258, ua2=114, fa2=252, head=16 + 6*sway)
        p = blend(dict(SUFFER, head=14 + 8*sway, torso=8 + 3*sway), go, clamp(abs(v)/20)*0.8)
        face = math.tanh(v/8) if decay > 0.03 else 1.0
        if b:
            ts = heart_time(i, T)
            face = lerp(face, 1.0, seg(ta, T[3] - 0.6, T[3]))
            p = blend(p, STAND, seg(ta, T[3] - 0.4, T[3] + 0.1))
            p = blend(p, dict(HANDS_UP, fa1=150 + 3*math.sin(tv*1.6 + i)), seg(ta, T[3], T[3] + 0.5))   # du'a
            p = blend(p, CROUCH, seg(ta, ts + 0.6, ts + 1.2))                                            # kneel through a crouch
            p = blend(p, dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6 + i), fa2=145 + 3*math.sin(tv*1.6 + i)), seg(ta, ts + 1.1, ts + 1.9))
            got = seg(ta, ts, ts + 0.5)
            ha = lerp(0.12 + 0.12*math.sin(tv*11 + i), 0.8, got) + 0.2*seg(ta, T[8], T[10])
            J = figure(cv, x, p, face, P['main'], pa, heart='light', heart_a=min(1, ha), width=12, glow_r=13)
            _bubble(cv, tv, i, J, x0, pop=seg(tv, POP_TV[i], POP_TV[i] + 0.35) * (1 - seg(ta, ts - 0.1, ts + 0.35)),
                    a=1 - seg(ta, ts, ts + 0.4))
            if ts - 0.1 < ta < ts + 1.0:                                    # the worry bursts into light
                q = seg(ta, ts - 0.1, ts + 1.0)
                for m in range(10):
                    ang = m*0.628
                    cv.drawCircle(x0 + math.cos(ang)*70*q, 990 + math.sin(ang)*50*q - 40*q, 4*(1 - q), fill(P['teal'], 0.9*(1 - q)))
            hx, hy = J['heart']
            if ts - 1.6 < ta < ts + 0.3:                                   # the light coming down into the heart
                u = seg(ta, ts - 1.6, ts)
                light_orb(cv, hx, lerp(930, hy, ease(u)), a=window(ta, ts - 1.6, ts + 0.3, 0.3), r=11, tv=tv)
            if got > 0: cv.drawCircle(hx, hy, 34*got, glow(P['teal'], 0.6*(1 - got), 12))
            rg = seg(ta, T[8], T[9] + 0.4)                                 # إيمانًا مع إيمانهم
            if rg > 0:
                r = 14 + 10*rg + 1.5*math.sin(tv*2 + i)
                cv.drawCircle(hx, hy, r, glow(P['teal'], 0.45*rg, 8))
                cv.drawCircle(hx, hy, r, stroke((225, 250, 242), 0.8*rg, 2.2))
        else:
            # at the end they stop, turn towards the believers and wonder
            face = lerp(face, 1.0 if x0 < CX else -1.0, seg(ta, T[15] - 0.2, T[15] + 0.7))
            p = blend(p, STAND, seg(ta, T[15] - 0.1, T[15] + 0.5))
            p = blend(p, dict(THINK, head=-4 + 5*math.sin(tv*0.8 + i)), seg(ta, T[15] + 0.4, T[16] + 0.4))
            J = figure(cv, x, p, face, P['heed'], 0.95*pa, heart='hollow', width=11, glow_r=6)
            _bubble(cv, tv, i, J, x0, pop=seg(tv, POP_TV[i], POP_TV[i] + 0.35), a=0.95)

def _bubble(cv, tv, i, J, x0, pop, a):
    if pop <= 0.01: return
    hx, hy = J['head']
    bx = min(max(x0 + 0.4*(hx - x0), 92), W - 92)
    thought_bubble(cv, tv, bx, 985, hx, hy, a*min(1, pop*3), 'scribble', pop=pop, j=i, light=True)
