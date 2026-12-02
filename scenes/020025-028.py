"""Ta-Ha 20:25-28 — قَالَ رَبِّ ٱشْرَحْ لِى صَدْرِى ۝ وَيَسِّرْ لِىٓ أَمْرِى ۝ وَٱحْلُلْ عُقْدَةً مِّن لِّسَانِى ۝ يَفْقَهُوا۟ قَوْلِى
(the du'a of Musa عليه السلام; here "you" is a person today making the same du'a before something hard — a modern door,
modern people; the Prophet is not depicted)
 frame 1 · قال رب اشرح لي صدري   close-up: dark bands squeeze his chest, he clutches it, short of breath; a tangled knot
                at his mouth; a closed door ahead. رب: he raises his hands. اشرح: the bands burst open into light, a wave
                spreads from his chest, he takes a deep breath and stands tall.
 ويسر لي أمري   thorny tangles on the path dissolve; the door swings open; he walks towards it on a lit path.
 واحلل عقدة من لساني   the knot at his mouth unravels into a straight thread of light.
 يفقهوا قولي    beyond the door a few people wait; he speaks with an open hand; waves of light reach them; they nod and
                their hearts light up. He puts his hand on his heart.
Words: 0 قَالَ 1 رَبِّ 2 ٱشْرَحْ 3 لِى 4 صَدْرِى 5 ۝ | 6 وَيَسِّرْ 7 لِىٓ 8 أَمْرِى 9 ۝ | 10 وَٱحْلُلْ 11 عُقْدَةً 12 مِّن 13 لِّسَانِى 14 ۝ |
       15 يَفْقَهُوا۟ 16 قَوْلِى 17 ۝
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {}
LEAD_IN = 0.25
FADE_IN = 0
END_CTA = 'آية كل يوم… تابعنا'

X0 = 300                     # where he stands at first
DOOR_X = 640                 # the door
X_IN = DOOR_X + 30           # where he stops after stepping through
LISTEN = [880, 965, 1045]    # the people beyond the door
STEP = 0.029

TIGHT = dict(STAND, torso=16, ua1=60, fa1=272, ua2=20, fa2=60, head=14)              # clutching his chest
DUA_UP = dict(STAND, torso=-2, ua1=42, fa1=150, ua2=38, fa2=146, head=-10)             # hands raised, palms up
BREATH = dict(STAND, torso=-8, ua1=18, fa1=24, ua2=12, fa2=18, head=-16)              # a deep breath, standing tall
SPEAK = dict(STAND, torso=-2, ua1=72, fa1=96, ua2=8, fa2=10, head=-4)                 # speaking, open hand
HAND_HEART = dict(STAND, torso=-2, ua1=60, fa1=272, ua2=6, fa2=10, head=-6)

def plan(T):
    return dict(t_raise=T[1] - 0.1, t_open=T[2] + 0.2, t_clear=T[6], t_door=T[7], t_walk0=T[7] + 0.3, t_walk1=T[9] + 0.6,
                t_knot=T[10] + 0.3, t_knot1=T[13] + 0.9, t_speak=T[15] - 0.1, t_heart=T[17] + 0.6)

def you(ta, tv, T):
    q = plan(T)
    gasp = 1 - seg(ta, q['t_open'], q['t_open'] + 0.6)
    p = dict(TIGHT, torso=TIGHT['torso'] + 4*math.sin(tv*9)*gasp, head=TIGHT['head'] + 3*math.sin(tv*9 + 1)*gasp)
    p = blend(p, DUA_UP, seg(ta, q['t_raise'], q['t_raise'] + 0.5))
    p = blend(p, BREATH, seg(ta, q['t_open'] + 0.2, q['t_open'] + 0.9))
    x = X0
    if ta >= q['t_walk0']:
        u = seg(ta, q['t_walk0'], q['t_walk1'])
        x = lerp(X0, X_IN, ease(u))
        p = blend(BREATH, dict(walk((x - X0)*STEP), torso=0, head=-6), seg(ta, q['t_walk0'], q['t_walk0'] + 0.3) * (1 - seg(ta, q['t_walk1'] - 0.35, q['t_walk1'])))
    if ta >= q['t_walk1'] - 0.35:
        p = blend(p, dict(STAND, head=-4), seg(ta, q['t_walk1'] - 0.35, q['t_walk1']))
    sp = seg(ta, q['t_speak'], q['t_speak'] + 0.4) * (1 - seg(ta, q['t_heart'], q['t_heart'] + 0.5))
    p = blend(p, dict(SPEAK, fa1=96 + 10*math.sin(tv*5), ua1=72 + 6*math.sin(tv*5 + 1)), sp)
    p = blend(p, HAND_HEART, seg(ta, q['t_heart'], q['t_heart'] + 0.5))
    return x, p

def _cam(cv, ta, x, q):
    u = ease(seg(ta, 0.4, 2.6))
    z = lerp(1.75, 1.0, u)
    cx, cy = lerp(X0 + 10, W/2, u), lerp(FLOOR - 300, FLOOR - 300, u)
    v = ease(seg(ta, q['t_walk1'] - 0.5, q['t_walk1'] + 1.0))          # move in on the room at the end
    z = lerp(z, 1.08, v); cx = lerp(cx, 845, v); cy = lerp(cy, FLOOR - 270, v)
    cv.translate(W/2, FLOOR - 300); cv.scale(z, z); cv.translate(-cx, -cy)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    sky(cv); stars(cv, tv, a=0.5 + 0.5*seg(ta, plan(T)['t_open'], plan(T)['t_open'] + 2))

def thorns(cv, x0, x1, a, seed=3):
    if a <= 0.01: return
    rnd = random.Random(seed)
    for j in range(int((x1 - x0)/14)):
        bx = rnd.uniform(x0, x1); h = rnd.uniform(30, 90)
        pth = skia.Path(); pth.moveTo(bx, FLOOR)
        px, py = bx, FLOOR
        for m in range(4):
            px += rnd.uniform(-22, 22); py -= h/4
            pth.lineTo(px, py)
            cv.drawLine(px, py, px + rnd.uniform(-12, 12), py + rnd.uniform(-10, 4), stroke((70, 64, 70), 0.9*a, 2))
        cv.drawPath(pth, stroke((58, 52, 60), a, 3))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    x, p = you(ta, tv, T)
    cv.save(); _cam(cv, ta, x, q)
    floor_line(cv, -300, W + 300)
    # the room beyond the door (warm, inviting once open)
    door_open = ease(seg(ta, q['t_door'], q['t_door'] + 1.2))
    cv.drawRect(skia.Rect(DOOR_X + 30, FLOOR - 330, W + 300, FLOOR), fill((26, 30, 42), 0.6))
    cv.drawRect(skia.Rect(DOOR_X + 30, FLOOR - 330, W + 300, FLOOR - 316), fill((60, 66, 84), 1))
    # the door: a frame, and a dark panel that swings open (narrows)
    cv.drawRect(skia.Rect(DOOR_X - 60, FLOOR - 320, DOOR_X + 60, FLOOR), stroke((100, 108, 128), 1, 6))
    if door_open > 0:
        cv.drawRect(skia.Rect(DOOR_X - 56, FLOOR - 316, DOOR_X + 56, FLOOR), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(DOOR_X - 56, 0), (DOOR_X + 56, 0)], [C(P['teal'], 0.25*door_open), C((228, 248, 240), 0.55*door_open)])))
    pw = 112*(1 - 0.85*door_open)
    cv.drawRect(skia.Rect(DOOR_X + 56 - pw, FLOOR - 316, DOOR_X + 56, FLOOR), fill((40, 44, 58), 1))
    cv.drawRect(skia.Rect(DOOR_X + 56 - pw, FLOOR - 316, DOOR_X + 56, FLOOR), stroke((86, 92, 112), 1, 3))
    cv.drawCircle(DOOR_X + 56 - pw + 16, FLOOR - 160, 5, fill((150, 156, 172), 1 - door_open))
    # ويسر لي أمري — thorns on the path dissolve; a lit path appears
    clear = seg(ta, q['t_clear'], q['t_clear'] + 1.2)
    thorns(cv, X0 + 80, DOOR_X - 80, 1 - clear)
    if 0 < clear < 1:
        rnd = random.Random(5)
        for j in range(40):
            cv.drawCircle(rnd.uniform(X0 + 80, DOOR_X - 80), FLOOR - rnd.uniform(0, 80) - 120*clear, 2.5, fill(P['teal'], 0.9*math.sin(clear*math.pi)))
    path_light(cv, X0 + 40, DOOR_X + 40, clear)
    # the people beyond the door: they turn, listen, nod — and understand
    sp = seg(ta, q['t_speak'], q['t_speak'] + 0.4)
    und = seg(ta, T[16], T[16] + 0.9)
    for j, lx in enumerate(LISTEN):
        nod = 6*math.sin(tv*3.2 + j)*und
        pl = dict(STAND, head=10*(1 - sp) + nod - 4*und, torso=2)
        figure(cv, lx, pl, -1, P['group'], 0.9*seg(ta, q['t_door'], q['t_door'] + 0.8), s=SC*0.92, heart='light',
               heart_a=0.1 + 0.8*seg(ta, T[16] + 0.15*j, T[16] + 0.6 + 0.15*j), width=11, glow_r=7)
    # "you"
    clos = seg(ta, q['t_open'], q['t_open'] + 0.6)
    J = fig_joints(x, p, 1)
    hx, hy = J['heart']; head = J['head']
    if clos < 1:                                                       # the bands squeezing his chest
        sh, hip = J['sh'], J['hip']
        for j in range(3):
            u = 0.35 + 0.18*j
            bx, by = lerp(hip[0], sh[0], u), lerp(hip[1], sh[1], u)
            rx = 26 + 30*clos + 2*math.sin(tv*20 + j)
            band = skia.Rect(bx - rx, by - 10, bx + rx, by + 10)
            cv.drawOval(band, stroke((150, 70, 80), 0.45*(1 - clos), 14))
            cv.drawOval(band, stroke((24, 20, 28), (1 - clos), 8))
            cv.drawOval(band, stroke((190, 120, 130), 0.85*(1 - clos), 2))
    if 0 < clos < 1 or ta < q['t_open'] + 2.5:                         # اشرح — the burst and the wave
        for r0 in (0.0, 0.35, 0.7):
            rr = seg(ta, q['t_open'] + r0, q['t_open'] + r0 + 1.6)
            if 0 < rr < 1:
                cv.drawCircle(hx, hy, 20 + 300*rr, stroke(P['teal'], 0.7*(1 - rr), 3))
        if 0 < clos < 1:
            for m in range(14):
                ang = m/14*2*math.pi
                cv.drawCircle(hx + math.cos(ang)*80*clos, hy + math.sin(ang)*60*clos, 3, fill((225, 250, 242), 1 - clos))
    if ta < q['t_open']:                                               # beads of sweat
        for j in range(3):
            u = ((tv*1.3 + j*0.33) % 1)
            cv.drawCircle(head[0] + 14 + 18*u, head[1] - 10 + 50*u*u, 3, fill((190, 210, 230), 0.8*(1 - u)))
    aura(cv, x - 240, x + 240, 0.35*clos)
    figure(cv, x, p, 1, P['main'], heart='light', heart_a=0.15 + 0.6*clos + 0.25*seg(ta, q['t_heart'], q['t_heart'] + 1), width=12, glow_r=12)
    # واحلل عقدة من لساني — the knot at his mouth unravels into a straight thread of light
    kx, ky = head[0] + 34, head[1] + 10
    un = ease(seg(ta, q['t_knot'], q['t_knot1']))
    if ta < q['t_knot1'] + 0.8:
        icon_scribble(cv, tv*(1 - un), kx, ky, 1, seed=11, r=24, col=(20, 22, 30)) if un < 0.02 else None
        if un >= 0.02:
            if 11 not in _SCR: icon_scribble(skia.Surface(4, 4).getCanvas(), 0, 0, 0, 0, seed=11)
            pts = _SCR[11]
            pth = skia.Path(); n = len(pts)
            for i, (px, py, ph) in enumerate(pts):
                sx, sy = kx + 24*px, ky + 24*py
                lx, ly = kx - 10 + 160*(i/n), ky + 3*math.sin(i*0.3 + tv*4)
                qx, qy = lerp(sx, lx, un), lerp(sy, ly, un)
                (pth.moveTo if i == 0 else pth.lineTo)(qx, qy)
            col = tuple(int(lerp(a, b, un)) for a, b in zip((20, 22, 30), (225, 250, 242)))
            if un > 0.3: cv.drawPath(pth, glow_stroke(P['teal'], 0.7*un, 5, 6))
            cv.drawPath(pth, stroke(col, 1 - seg(ta, q['t_knot1'] + 0.2, q['t_knot1'] + 0.8), 2.2))
    # يفقهوا قولي — waves of light from him to them
    if sp > 0 and ta < q['t_heart'] + 0.5:
        for j in range(4):
            u = ((tv*0.7 + j*0.25) % 1)
            wx = lerp(kx + 10, LISTEN[1] - 60, u)
            arc = skia.Path(); arc.addArc(skia.Rect(wx - 18, ky - 30, wx + 18, ky + 30), -60, 120)
            cv.drawPath(arc, glow_stroke(P['teal'], 0.6*sp*math.sin(u*math.pi), 4, 4))
            cv.drawPath(arc, stroke((225, 250, 242), 0.9*sp*math.sin(u*math.pi), 2.5))
    cv.restore()

from reelkit import kit as _kit
_SCR = _kit._SCRIBBLE
