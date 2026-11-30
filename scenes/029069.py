"""Al-'Ankabut 29:69 — وَٱلَّذِينَ جَٰهَدُوا۟ فِينَا لَنَهْدِيَنَّهُمْ سُبُلَنَا ۚ وَإِنَّ ٱللَّهَ لَمَعَ ٱلْمُحْسِنِينَ
Built on the 30 Nov performance review: short, no fade from black, close-up action in frame 1, turn by ~2 s.
Concept (v5): a mountain of ledges in wind and rain; a glowing mosque on the summit. Each ledge is a hard act of obedience
(صلاة الفجر ← غضّ البصر ← ترك الحرام ← الصبر) and before each one he faces its hardship:
 frame 1   a gust knocks "you" off the ledge; he lands on his knees, exhausted.
 جاهدوا    an alarm clock rings beside him in the dark — he gets up and climbs onto «صلاة الفجر».
 فينا      a glowing phone floats in front of him — he turns his back on it, then climbs onto «غضّ البصر».
 لنهدينهم  a shadowy arm reaches out of the dark behind him offering cash — he turns, refuses with his hand, and climbs
           onto «ترك الحرام».
 سبلنا     the way ahead lights up faintly; a heavy gust drives him back, he braces, and climbs onto «الصبر» — the summit.
 وإن الله لمع المحسنين  the storm clears, the mosque's light washes over him; sujood, then he sits up into du'a.
The climb uses leg IK: each foot is planted on a real step while the body pushes up over it (Salim: the old climb floated).
Words: 0 وَٱلَّذِينَ 1 جَٰهَدُوا۟ 2 فِينَا 3 لَنَهْدِيَنَّهُمْ 4 سُبُلَنَاۚ | 5 وَإِنَّ 6 ٱللَّهَ 7 لَمَعَ 8 ٱلْمُحْسِنِينَ
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {}
LEAD_IN = 0.25
FADE_IN = 0

RUN, RISE = 120, 70                                   # one stair = one stride
X1 = 230
LEDGES = [(-300, X1, FLOOR)] + [(X1 + RUN*i, X1 + RUN*(i + 1), FLOOR - RISE*(i + 1)) for i in range(4)] + [(X1 + RUN*4, W + 300, FLOOR - RISE*5)]
def ly(i): return LEDGES[i][2]
def stance(i): return LEDGES[i][0] + 70 if 0 < i < 5 else (LEDGES[5][0] + 70 if i == 5 else 160)
SUMMIT_Y = ly(5)
ACTS = ['صلاة الفجر', 'غضّ البصر', 'ترك الحرام', 'الصبر']
MOSQUE_X = 1000
s_ = SC
STAND_H = (L_TH + L_SH)*s_*0.985                      # hip height above the feet when standing

# upper-body poses (legs come from IK)
ARMS_CLIMB = dict(torso=24, ua1=95, fa1=235, ua2=40, fa2=70, head=-4)       # near hand shields the face, far hand on the knee
ARMS_TIRED = dict(torso=26, ua1=26, fa1=60, ua2=18, fa2=52, head=20)        # hands on knees, catching breath
ARMS_UP = dict(torso=4, ua1=10, fa1=6, ua2=-8, fa2=-3, head=0)
ARMS_STOP = dict(torso=-6, ua1=84, fa1=86, ua2=20, fa2=40, head=-6)         # refusing
ARMS_BRACE = dict(torso=-12, ua1=95, fa1=235, ua2=60, fa2=100, head=6)
REACH = dict(STAND, torso=-4, ua1=165, fa1=172, ua2=150, fa2=160, head=-26)
FALLING = dict(STAND, hip=92, torso=-24, th1=10, sh1=-20, th2=46, sh2=-10, ua1=170, fa1=200, ua2=130, fa2=165, head=-20)

def ik_leg(hip, foot, face):
    """Two-bone IK, knee bending forward. Returns (thigh, shin) angles in the rig's convention."""
    a, b = L_TH*s_, L_SH*s_
    dx, dy = (foot[0] - hip[0])*face, foot[1] - hip[1]
    D = max(abs(a - b) + 1e-3, min(a + b - 1e-3, math.hypot(dx, dy)))
    phi = math.degrees(math.atan2(dx, dy))
    alpha = math.degrees(math.acos(max(-1, min(1, (a*a + D*D - b*b)/(2*a*D)))))
    th = phi + alpha
    kx, ky = math.sin(math.radians(th))*a, math.cos(math.radians(th))*a
    sh = math.degrees(math.atan2(dx - kx, dy - ky))
    return th, sh

def ik_pose(hip, f1, f2, arms, face=1.0):
    th1, sh1 = ik_leg(hip, f1, face if abs(face) > 0.08 else 1)
    th2, sh2 = ik_leg(hip, f2, face if abs(face) > 0.08 else 1)
    return dict(STAND, **arms, hip=(FLOOR - hip[1])/s_, th1=th1, sh1=sh1, th2=th2, sh2=sh2)

def lifted(p, level_y):
    """An FK pose standing on a ledge at level_y (the rig always measures the hip from FLOOR)."""
    return dict(p, hip=p['hip'] + (FLOOR - level_y)/s_)

def arc(p0, p1, u, lift):
    u = clamp(u)
    return (lerp(p0[0], p1[0], ease(u)), lerp(p0[1], p1[1], ease(min(1, u*1.5))) - lift*math.sin(math.pi*u))

def climb(u, i, arms_end):
    """Climb from ledge i to ledge i+1 (u 0→1): lean in and shift forward, lead foot up onto the step, push up over it,
    back foot follows, settle — feet always planted except the one that is stepping."""
    x0, y0, y1 = stance(i), ly(i), ly(i + 1)
    xe = stance(i + 1)
    edge = LEDGES[i + 1][0]
    # feet
    f1a, f1b, f1c = (x0 + 8, y0), (edge + 28, y1), (xe + 8, y1)
    f2a, f2b = (x0 - 8, y0), (xe - 8, y1)
    f1 = arc(f1a, f1b, seg(u, 0.12, 0.40), 34) if u < 0.8 else arc(f1b, f1c, seg(u, 0.8, 0.97), 12)
    f2 = f2a if u < 0.52 else arc(f2a, f2b, seg(u, 0.52, 0.84), 46)
    # hip: shift forward low, then drive up over the lead foot, then settle over both feet
    hx = lerp(x0, edge - 4, ease(seg(u, 0.0, 0.42)))
    hx = lerp(hx, edge + 38, ease(seg(u, 0.42, 0.72)))
    hx = lerp(hx, xe, ease(seg(u, 0.72, 1.0)))
    low = 16*math.sin(math.pi*seg(u, 0.05, 0.5))
    hy = lerp(y0 - STAND_H + low, y1 - STAND_H + 4, ease(seg(u, 0.42, 0.75)))
    arms = blend(ARMS_TIRED, ARMS_CLIMB, seg(u, 0.0, 0.2))
    arms = blend(arms, arms_end, seg(u, 0.8, 1.0))
    return hx, ik_pose((hx, hy), f1, f2, {k: arms[k] for k in ('torso', 'ua1', 'fa1', 'ua2', 'fa2', 'head')})

def rest_pose(i, arms, bend=0.0, face=1.0, dx=0.0):
    """Standing on ledge i with both feet planted; bend lowers the hips (tired)."""
    x = stance(i) + dx; y = ly(i)
    hip = (x, y - STAND_H + 22*bend)
    return x, ik_pose(hip, (x + 8, y), (x - 8, y), {k: arms[k] for k in ('torso', 'ua1', 'fa1', 'ua2', 'fa2', 'head')}, face)

def plan(T):
    s0 = max(2.35, T[1] + 0.7)
    S = [s0 + 2.1*j for j in range(4)]
    return dict(t_rise=T[1], steps=S, dur=1.25, t_top=S[-1] + 1.25, t_sj=S[-1] + 1.25 + 0.8)

def you(ta, tv, T):
    q = plan(T); S, dur = q['steps'], q['dur']; face, tilt = 1.0, 0.0
    breath = 3*math.sin(tv*5)
    if ta < 0.15:                                                     # frame 1: straining for the ledge above
        x = LEDGES[2][1] - 25
        p = lifted(dict(REACH, ua1=165 + 6*math.sin(tv*9), fa1=172 + 6*math.sin(tv*9)), ly(2))
    elif ta < 0.75:                                                   # knocked off by the gust
        u = seg(ta, 0.15, 0.75)
        x = lerp(LEDGES[2][1] - 25, stance(1), ease(u))
        yy = lerp(ly(2), ly(1), u*u) - 18*math.sin(u*math.pi)
        p = lifted(blend(REACH, FALLING, seg(u, 0, 0.4)), yy); tilt = -18*math.sin(u*math.pi)
    elif ta < q['t_rise'] + 0.7:                                      # on his knees… the alarm… he gets up
        x = stance(1)
        p = blend(FALLING, CROUCH, seg(ta, 0.75, 0.95))
        p = blend(p, dict(KNEEL_SAD, head=40), seg(ta, 0.9, 1.3))
        p = blend(p, CROUCH, seg(ta, q['t_rise'], q['t_rise'] + 0.35))
        p = lifted(p, ly(1))
        _, pr = rest_pose(1, ARMS_TIRED, bend=1.0)
        p = blend(p, pr, seg(ta, q['t_rise'] + 0.3, q['t_rise'] + 0.7))
    else:
        # which ledge / climb are we in?
        i = 1; x, p = rest_pose(1, dict(ARMS_TIRED, torso=ARMS_TIRED['torso'] + breath), bend=1.0)
        for j, t0 in enumerate(S):
            if ta >= t0:
                lvl = 1 + j
                if ta < t0 + dur:
                    x, p = climb(seg(ta, t0, t0 + dur), lvl, ARMS_TIRED)
                else:
                    x, p = rest_pose(lvl + 1, dict(ARMS_TIRED, torso=ARMS_TIRED['torso'] + breath), bend=1.0)
                    i = lvl + 1
        # the hardships between climbs
        if i == 2 and ta < S[1]:                                       # the phone: he straightens, then turns his back on it
            w = seg(ta, S[1] - 0.85, S[1] - 0.6) * (1 - seg(ta, S[1] - 0.3, S[1] - 0.05))
            face = lerp(1, -1, w)
            arms = blend(ARMS_TIRED, dict(ARMS_UP, head=14), max(w, seg(ta, S[1] - 1.0, S[1] - 0.85)*(1 - seg(ta, S[1] - 0.2, S[1]))))
            x, p = rest_pose(2, arms, bend=0.3, face=face)
        if i == 3 and ta < S[2]:                                       # the cash from behind: turns, refuses, turns back
            w = seg(ta, S[2] - 0.95, S[2] - 0.7) * (1 - seg(ta, S[2] - 0.3, S[2] - 0.05))
            face = lerp(1, -1, w)
            arms = blend(ARMS_TIRED, ARMS_STOP, window(ta, S[2] - 0.85, S[2] - 0.2, 0.2))
            x, p = rest_pose(3, arms, bend=0.3*(1 - w), face=face)
        if i == 4 and ta < S[3]:                                       # the gust: driven back, braces
            g = window(ta, S[3] - 0.95, S[3] + 0.05, 0.25)
            arms = blend(ARMS_TIRED, ARMS_BRACE, g)
            x, p = rest_pose(4, arms, bend=0.5*g, dx=-22*g)
            tilt = -6*g
        # the summit: stand, sujood towards the mosque, then sit up into du'a
        if ta >= q['t_top']:
            x = stance(5)
            _, pt = rest_pose(5, ARMS_TIRED, bend=1.0)
            p = blend(pt, lifted(STAND, SUMMIT_Y), seg(ta, q['t_top'] + 0.1, q['t_top'] + 0.7))
        if ta >= q['t_sj']:
            t_up = q['t_sj'] + 1.9 + 1.8
            p = to_sujood(ta, q['t_sj'], 1.9, STAND) if ta < t_up else from_sujood(ta, t_up, 1.9)      # rises straight into du'a
            osc = seg(ta, t_up + 1.0, t_up + 1.6)
            p = dict(p, fa1=p['fa1'] + 3*math.sin(tv*1.6)*osc, fa2=p['fa2'] + 3*math.sin(tv*1.6)*osc)
            p = lifted(p, SUMMIT_Y)
    return x, p, face, tilt

def _cam(cv, ta, x, y, q):
    z0 = lerp(1.6, 1.4, ease(seg(ta, 0.6, 1.6)))
    out = ease(seg(ta, q['t_top'] - 0.2, q['t_top'] + 1.6))
    z = lerp(z0, 1.0, out)
    cx, cy = lerp(x + 40, W/2, out), lerp(y - 140, FLOOR - 250, out)
    cv.translate(W/2, FLOOR - 250); cv.scale(z, z); cv.translate(-cx, -cy)

def _cam_target(ta, tv, T):
    """Smoothed position (average of the last ~0.5 s) so the camera glides."""
    xs = ys = 0
    for k in range(6):
        x, p, *_ = you(ta - k*0.09, tv - k*0.09, T)
        xs += x; ys += FLOOR - p['hip']*s_ + 100*s_
    return xs/6, ys/6

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    sky(cv); stars(cv, tv, a=0.4 + 0.6*seg(ta, q['t_top'], q['t_top'] + 1.5))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); S = q['steps']
    x, p, face, tilt = you(ta, tv, T)
    cx, cy = _cam_target(ta, tv, T)
    cv.save(); _cam(cv, ta, cx, cy, q)
    top = seg(ta, q['t_top'] - 0.2, q['t_top'] + 0.9)
    storm = 1 - seg(ta, q['t_top'] - 0.3, q['t_top'] + 1.0)
    gust = window(ta, S[3] - 1.0, S[3] + 0.2, 0.3)
    rain(cv, tv, a=(0.7 + 0.3*gust)*storm, x0=-300, x1=W + 300, n=90 + int(60*gust))
    dust_storm(cv, tv, a=(0.7 + 0.5*gust)*storm, y0=850, y1=1380, n=60)
    if ta < 0.6 or gust > 0:
        g = max(window(ta, -0.25, 0.5, 0.2), gust)
        for j in range(10):
            yy = 950 + j*24; xx = 1000 - ((ta + 0.25)*1600 + j*90) % 1100
            cv.drawLine(xx, yy, xx + 160, yy - 8, stroke(DUST, 0.55*g, 2.5))
    # the mosque on the summit and its light
    gr = 300 + 420*top
    cv.drawCircle(MOSQUE_X - 40, SUMMIT_Y - 90, gr, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (MOSQUE_X - 40, SUMMIT_Y - 90), gr, [C(P['teal'], 0.30 + 0.30*top), C(P['teal'], 0.10 + 0.12*top), C(P['teal'], 0)], [0, 0.45, 1])))
    mosque(cv, MOSQUE_X, SUMMIT_Y, s=0.78, a=0.55 + 0.45*top)
    rising_light(cv, tv, MOSQUE_X - 300, MOSQUE_X + 120, amount=0.9*top, base_y=SUMMIT_Y + 30)
    # the mountain
    m = skia.Path(); m.moveTo(-400, FLOOR + 3)
    for (x0, x1, t_) in LEDGES: m.lineTo(x0, t_); m.lineTo(x1, t_)
    m.lineTo(W + 300, FLOOR + 3); m.close()
    cv.drawPath(m, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, SUMMIT_Y), (0, FLOOR)], [C((34, 40, 56), 1), C((16, 20, 30), 1)])))
    rnd = random.Random(5)
    for (x0, x1, t_) in LEDGES[1:]:
        for _ in range(2):
            ccx = rnd.uniform(x0 - 8, x0 + 8); ccy = rnd.uniform(t_ + 12, t_ + 50)
            cv.drawLine(ccx, ccy, ccx + rnd.uniform(-12, 12), ccy + rnd.uniform(12, 24), stroke((60, 68, 86), 0.7, 2))
    edge = skia.Path(); edge.moveTo(-400, FLOOR)
    for (x0, x1, t_) in LEDGES: edge.lineTo(x0, t_); edge.lineTo(x1, t_)
    cv.drawPath(edge, stroke((96, 104, 126), 0.95, 3))
    # the acts on the steps; the way ahead glows faintly on سبلنا; each step he reaches lights up
    ahead = seg(ta, T[4] - 0.2, T[4] + 0.8)
    for j, t0 in enumerate(S):
        x0, x1, t_ = LEDGES[2 + j]; x1 = min(x1, x0 + RUN)
        lit = seg(ta, t0 + 0.75*q['dur'], t0 + q['dur'] + 0.2)
        a = max(lit, 0.35*ahead)
        if a > 0:
            cv.drawLine(x0, t_, x1, t_, glow_stroke(P['teal'], 0.9*a, 10, 8))
            cv.drawLine(x0, t_, x1, t_, stroke((225, 250, 242), a, 6))
        col = tuple(int(lerp(c0, c1, lit)) for c0, c1 in zip((150, 156, 172), (225, 250, 242)))
        draw_text_center(cv, text_image(ACTS[j], 22, col), (x0 + x1)/2, t_ + 34, 0.85 + 0.15*lit)
    sp = max(0.3*ahead, ease(seg(ta, q['t_top'], q['t_top'] + 1.6)))
    if sp > 0:
        sx = stance(5) + 40
        for (ex, ey) in ((MOSQUE_X - 20, SUMMIT_Y - 6), (1220, SUMMIT_Y - 150), (1220, SUMMIT_Y - 40)):
            pth = skia.Path(); pth.moveTo(sx, SUMMIT_Y)
            pth.quadTo(lerp(sx, ex, 0.5), lerp(SUMMIT_Y, ey, 0.5) + 25, lerp(sx, ex, sp), lerp(SUMMIT_Y, ey, sp))
            cv.drawPath(pth, glow_stroke(P['teal'], 0.7*sp, 16, 10)); cv.drawPath(pth, stroke((225, 250, 242), sp, 5))
    # the hardships
    ca = window(ta, 0.9, S[0] + 0.3, 0.3)
    if ca > 0:
        alarm_clock(cv, tv, stance(1) - 95, ly(1) - 36, ca, ring=window(ta, 1.1, q['t_rise'] + 0.6, 0.15), s=0.85)
        moon(cv, x=stance(1) + 110, y=ly(1) - 330, a=0.6*ca)
    pa = window(ta, S[1] - 1.0, S[1] - 0.15, 0.25)
    if pa > 0:
        phone_glow(cv, tv, stance(2) + 85, ly(2) - 185, pa, s=0.8)
    ha = window(ta, S[2] - 1.05, S[2] - 0.15, 0.2)
    if ha > 0:
        reach = seg(ta, S[2] - 1.05, S[2] - 0.8) * (1 - seg(ta, S[2] - 0.45, S[2] - 0.2))
        bribe_hand(cv, tv, stance(3) - 290, ly(3) - 175, 0.55*reach, a=ha, side=1)
    bm = seg(ta, q['t_top'] + 0.4, q['t_top'] + 1.6)
    aura(cv, x - 260, x + 260, 0.4*top + 0.4*bm)
    heart_a = 0.15 + 0.2*seg(ta, q['t_rise'], q['t_top']) + 0.35*top + 0.3*seg(ta, q['t_sj'] + 1.9, q['t_sj'] + 3.0)
    figure(cv, x, p, face, P['main'], heart='light', heart_a=min(1, heart_a), tilt=tilt, width=12, glow_r=12)
    cv.restore()
