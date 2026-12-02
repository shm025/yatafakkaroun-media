"""Aal 'Imran 3:139 — وَلَا تَهِنُوا۟ وَلَا تَحْزَنُوا۟ وَأَنتُمُ ٱلْأَعْلَوْنَ إِن كُنتُم مُّؤْمِنِينَ   (whole ayah, ~17 s)
Concept:
 frame 1 · ولا تهنوا   close-up in pouring rain: "you" on his knees, face in his hands, a small dark cloud raining on him;
                      his glow dimmed and grey, trembling. On تهنوا he puts a hand to the ground and pushes.
 ولا تحزنوا           the cloud over him breaks apart, the rain stops around him; he lifts his head and stands, colour back.
 وأنتم الأعلون        the ground under his feet rises as a rock pillar and carries him up through the storm clouds —
                      the storm ends up below him; he stands tall under a clear starry sky.
 إن كنتم مؤمنين       hand on his heart: it blazes with light (that is what lifted him). He kneels in du'a on the summit.
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {2: 2.45, 4: 4.92, 5: 5.85, 6: 7.75, 7: 8.85, 8: 10.05}
LEAD_IN = 0.25
FADE_IN = 0
END_CTA = 'آية كل يوم… تابعنا'

X = 540
RISE = 560                                      # how high the pillar lifts him
CLOUD_Y = FLOOR - 470                           # the storm layer (world coords): above his head at first, far below him at the end
WEAK = (150, 156, 172)
SAD = dict(KNEEL_SAD, torso=40, head=40, ua1=100, fa1=240, ua2=95, fa2=235)          # face in his hands
PUSH_UP = dict(STAND, hip=50, torso=50, th1=82, sh1=-6, th2=14, sh2=-96, ua1=34, fa1=8, ua2=100, fa2=240, head=26)
TALL = dict(STAND, torso=-4, head=-12, ua1=8, fa1=6, ua2=-6, fa2=-4)
HAND_HEART = dict(STAND, torso=-2, ua1=60, fa1=272, ua2=6, fa2=10, head=-8)

def plan(T):
    return dict(t_push=T[1] + 1.2, t_clear=T[3] - 0.2, t_look=T[3] + 0.2, t_stand=T[3] + 0.8,
                t_rise0=T[4] + 0.05, t_rise1=T[6] - 0.1, t_heart=T[7] - 0.2, t_kneel=T[8] + 1.6)

def rise(ta, q): return RISE*ease(seg(ta, q['t_rise0'], q['t_rise1']))

def you(ta, tv, T):
    q = plan(T)
    trem = 1 - seg(ta, q['t_push'], q['t_stand'])
    p = dict(SAD, torso=SAD['torso'] + 2.5*math.sin(tv*21)*trem)
    p = blend(p, PUSH_UP, seg(ta, q['t_push'], q['t_push'] + 0.5))                    # تهنوا — a hand to the ground
    p = blend(p, dict(PUSH_UP, head=-6, ua2=40, fa2=60), seg(ta, q['t_look'], q['t_look'] + 0.5))   # lifts his head
    p = blend(p, CROUCH, seg(ta, q['t_stand'], q['t_stand'] + 0.4))
    p = blend(p, TALL, seg(ta, q['t_stand'] + 0.35, q['t_stand'] + 0.9))
    p = blend(p, HAND_HEART, seg(ta, q['t_heart'], q['t_heart'] + 0.5))
    if ta >= q['t_kneel']:
        p = blend(HAND_HEART, CROUCH, seg(ta, q['t_kneel'], q['t_kneel'] + 0.6))
        p = blend(p, dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['t_kneel'] + 0.5, q['t_kneel'] + 1.3))
    return p

def _cam(cv, ta, q):
    """Close-up at first, then a steady frame that rises with him (so the world sinks away below)."""
    u = ease(seg(ta, 0.35, 2.4))
    z = lerp(1.65, 1.1, u)
    cy = lerp(FLOOR - 200, FLOOR - 290, u) - rise(ta, q)
    cv.translate(W/2, FLOOR - 290); cv.scale(z, z); cv.translate(-X, -cy)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    up = seg(ta, q['t_rise0'] + 0.8, q['t_rise1'])
    sky(cv, [int(lerp(a, b, 0.5*(1 - up))) for a, b in zip(P['night'], (34, 38, 48))])
    stars(cv, tv, a=0.15 + 0.85*up)
    if up > 0:                                                    # a clear, wide sky above the storm
        rnd = random.Random(9)
        for j in range(110):
            uu, vv, ph = rnd.random(), rnd.random(), rnd.uniform(0, 6.28)
            cv.drawCircle(uu*W, 90 + vv*1100, rnd.uniform(0.7, 1.9), fill((225, 235, 245), up*(0.35 + 0.3*math.sin(tv*1.4 + ph))))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    p = you(ta, tv, T)
    r = rise(ta, q)
    cv.save(); _cam(cv, ta, q)
    clear = seg(ta, q['t_clear'], q['t_clear'] + 1.0)
    # the world below: floor, rain, and the storm layer he rises through
    floor_line(cv, -400, W + 400)
    cv.save(); cv.clipRect(skia.Rect(-600, CLOUD_Y, W + 600, FLOOR + 40))        # rain only falls below the storm layer
    cv.translate(0, CLOUD_Y)
    for (x0, x1, a, n) in ((-400, X - 140 + 140*(1 - clear), 0.85, 60), (X + 140 - 140*(1 - clear), W + 400, 0.85, 60), (X - 140, X + 140, 0.85*(1 - clear), 24)):
        rain(cv, tv, a=a, x0=x0, x1=x1, n=n)
    cv.restore()
    # the rock pillar that lifts him (its top is under his feet)
    top = FLOOR - r
    if r > 1:
        pil = skia.Path(); pil.moveTo(X - 120, FLOOR + 400); pil.lineTo(X - 105, top + 18); pil.lineTo(X - 78, top)
        pil.lineTo(X + 82, top); pil.lineTo(X + 108, top + 22); pil.lineTo(X + 124, FLOOR + 400); pil.close()
        cv.drawPath(pil, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(0, top), (0, FLOOR + 200)], [C((44, 50, 66), 1), C((18, 22, 32), 1)])))
        cv.drawPath(pil, stroke((100, 108, 130), 0.9, 3))
        rnd = random.Random(4)
        for j in range(int(r/45)):
            cy = top + 30 + j*45 + rnd.uniform(-8, 8); cx = X + rnd.uniform(-80, 80)
            cv.drawLine(cx, cy, cx + rnd.uniform(-20, 20), cy + rnd.uniform(14, 28), stroke((70, 78, 98), 0.7, 2))
        cv.drawLine(X - 78, top, X + 82, top, glow_stroke(P['teal'], 0.5*seg(ta, q['t_rise1'] - 0.5, q['t_rise1'] + 0.5), 6, 8))
    # the storm layer: dark clouds across the whole width at CLOUD_Y (he rises up through them)
    for j in range(7):
        cx = -120 + j*230 + 20*math.sin(tv*0.4 + j)
        dark_cloud(cv, cx, CLOUD_Y + 30*math.sin(j*1.7), a=0.95, w=360, tv=tv)
    # thunder flicker in the storm (stronger before he rises)
    fl = max(0, math.sin(tv*2.3))**30 + max(0, math.sin(tv*1.7 + 2))**40
    if fl > 0.05:
        cv.drawRect(skia.Rect(-600, CLOUD_Y - 260, W + 600, CLOUD_Y + 220), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, CLOUD_Y - 260), (0, CLOUD_Y + 220)], [C((200, 210, 230), 0), C((200, 210, 230), 0.12*fl), C((200, 210, 230), 0)], [0, 0.5, 1])))
    # his own small rain cloud of sadness — breaks apart on تحزنوا
    sad = 1 - clear
    if sad > 0.01:
        hy = FLOOR - 330
        for j in range(3):
            off = 60*clear*(j - 1)
            dark_cloud(cv, X - 30 + j*30 + off, hy - 10*j, a=sad, w=170, tv=tv)
        rain(cv, tv, a=0.9*sad, x0=X - 80, x1=X + 80, n=16)
    # إن كنتم مؤمنين — the heart blazes
    ha = seg(ta, q['t_heart'], q['t_heart'] + 0.8)
    strength = seg(ta, q['t_push'], q['t_stand'] + 0.8)
    col = tuple(int(lerp(a, b, strength)) for a, b in zip(WEAK, P['main']))
    J = fig_joints(X, p, 1, y=-r)
    hx, hy = J['heart']
    if ha > 0:
        for j in range(12):                                         # rays
            ang = j/12*2*math.pi + tv*0.15
            L1, L2 = 30, 30 + 110*ha
            cv.drawLine(hx + math.cos(ang)*L1, hy + math.sin(ang)*L1, hx + math.cos(ang)*L2, hy + math.sin(ang)*L2,
                        glow_stroke(P['teal'], 0.55*ha, 4, 5))
        cv.drawCircle(hx, hy, 70*ha, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (hx, hy), max(1, 70*ha), [C((230, 250, 244), 0.8*ha), C(P['teal'], 0.3*ha), C(P['teal'], 0)], [0, 0.4, 1])))
    aura(cv, X - 260, X + 260, 0.3*strength + 0.4*ha)
    rising_light(cv, tv, X - 150, X + 150, amount=0.7*ha, base_y=FLOOR - r + 30)
    heart_a = 0.08 + 0.3*strength + 0.62*ha
    figure(cv, X, p, 1, col, 1.0, heart='light', heart_a=min(1, heart_a), y=-r, width=12, glow_r=int(4 + 9*strength))
    cv.restore()
