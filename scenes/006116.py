"""Al-An'am 6:116 — وَإِن تُطِعْ أَكْثَرَ مَن فِى ٱلْأَرْضِ يُضِلُّوكَ عَن سَبِيلِ ٱللَّهِ …
Concept (Salim's scenario, v2): a line of seven blindfolded blue-slate people shuffles left, each with a hand on the
shoulder of the one ahead. "You" (white, also blindfolded) walks at the back, following them. On سبيل الله a ray of light
slants in from the right behind them; they keep walking away from it towards a pit of fire. From يضلوك the front ones
step off the edge into the flames one after another, blindly. On وإن هم you stop, pull the blindfold off, see the line
vanishing into the pit and step back (يخرصون). Then you turn around and sprint into the ray of light.
Words: 0 وَإِن 1 تُطِعْ 2 أَكْثَرَ 3 مَن 4 فِى 5 ٱلْأَرْضِ 6 يُضِلُّوكَ 7 عَن 8 سَبِيلِ 9 ٱللَّهِ | 10 إِن 11 يَتَّبِعُونَ
       12 إِلَّا 13 ٱلظَّنَّ | 14 وَإِنْ 15 هُمْ 16 إِلَّا 17 يَخْرُصُونَ
"""
import math
from reelkit.kit import *

TIMING_OVERRIDES = {}
EDGE = 280               # cliff edge; the fire pit is to the left
RAY_X = 900              # where the ray of light meets the floor
N = 7                    # blind followers
SP = 88                  # spacing in the line
GS = SC*0.82             # their scale
CROWD = (92, 112, 142)   # blue-slate: clearly not "you"
BAND = (30, 34, 46)      # blindfold cloth
CLOTH = (70, 78, 96)     # the dropped blindfold (lighter so it reads on the floor)
V = 46.0                 # walking speed (px/s)
STEP = 0.036             # walk phase per px at scale GS — feet stay planted (no sliding)
RUN_STEP = 0.022         # run phase per px

def x_lead0(T): return EDGE + V*T[6]          # first one reaches the edge on يُضِلُّوكَ
def D(ta): return V*ta
def fall_time(i, T): return T[6] + i*SP/V

# ---- "you" ----
def you_stop_times(T): return T[12], T[13] + 0.5     # slows on إلا, stands still just after الظن

def you_D(ta, T):
    t0, t1 = you_stop_times(T)
    if ta < t0: return D(ta)
    u = clamp((ta - t0)/(t1 - t0))
    return D(t0) + V*(t1 - t0)*(u - u*u/2)           # linear deceleration to a stop

def you_timeline(T):
    _, t_stop = you_stop_times(T)
    t_hand = T[14] - 0.1              # hand to the blindfold on وَإِنْ
    t_off = T[15]                     # pulled off on هُمْ
    t_back = T[17] - 0.2              # recoils on يَخْرُصُونَ
    t_turn = fall_time(N-1, T) + 0.8  # after the one he was following is gone
    t_go = t_turn + 0.9
    t_in = t_go + 1.9
    return t_stop, t_hand, t_off, t_back, t_turn, t_go, t_in

REMOVE_UP = dict(STAND, torso=-2, ua1=95, fa1=235, head=-4)       # near hand at the blindfold
REMOVE_DOWN = dict(STAND, torso=0, ua1=58, fa1=40, head=-6)       # cloth pulled away and down
RECOIL = dict(STAND, hip=97, torso=-12, th1=-14, sh1=-10, th2=10, sh2=6, ua1=55, fa1=95, ua2=40, fa2=80, head=-8)
IN_LIGHT = dict(STAND, torso=-4, head=-12, ua1=20, fa1=30, ua2=-14, fa2=-6)

def you_state(ta, T):
    t_stop, t_hand, t_off, t_back, t_turn, t_go, t_in = you_timeline(T)
    x = x_lead0(T) + N*SP - you_D(ta, T)
    if ta < t_stop - 0.2:
        p = dict(walk(you_D(ta, T)*STEP), ua1=62, fa1=70)   # hand reaching for the shoulder ahead
        p = blend(p, STAND, seg(ta, you_stop_times(T)[0] + 0.3, t_stop + 0.1))
    else:
        p = STAND
    p = blend(p, REMOVE_UP, seg(ta, t_hand, t_hand + 0.6))
    p = blend(p, REMOVE_DOWN, seg(ta, t_off, t_off + 0.55))
    rb = seg(ta, t_back, t_back + 0.7)
    p = blend(p, RECOIL, rb); x += 46*rb
    p = blend(p, STAND, seg(ta, t_turn - 0.4, t_turn + 0.2))
    face = lerp(-1, 1, seg(ta, t_turn, t_turn + 0.9))
    if ta >= t_go:                                            # sprint into the ray
        u = clamp((ta - t_go)/(t_in - t_go))
        xs = x
        x = lerp(xs, RAY_X, ease(u))                           # smooth start and arrival
        p = blend(STAND, run((x - xs)*RUN_STEP), seg(ta, t_go, t_go + 0.35) * (1 - seg(ta, t_in - 0.45, t_in + 0.15)))
        p = blend(p, IN_LIGHT, seg(ta, t_in + 0.2, t_in + 1.4))
    return x, p, face

def background(cv, k):
    sky(cv); stars(cv, k.tv)
    floor_line(cv, EDGE, W)
    cliff(cv, EDGE, side=-1)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    t_stop, t_hand, t_off, t_back, t_turn, t_go, t_in = you_timeline(T)
    # سبيل الله — a ray of light behind them, which they walk away from
    pa = 0.4*seg(ta, T[8] - 0.2, T[9] + 0.4) + 0.4*seg(ta, t_turn, t_go + 0.6) + 0.6*seg(ta, t_in, t_in + 1.0)
    side_ray(cv, RAY_X, pa, w=300, tv=tv)
    rising_light(cv, tv, RAY_X - 110, RAY_X + 110, amount=0.6*seg(ta, t_in - 0.3, t_in + 1.2), base_y=1380)
    # the line of blind followers
    for i in range(N):
        tf = fall_time(i, T)
        x = x_lead0(T) + i*SP - D(ta)
        if x > W + 80: continue
        ph = D(ta)*STEP + i*1.1
        if i == 0: p = dict(walk(ph), ua1=70, fa1=82, ua2=52, fa2=66)   # front one gropes forward
        else: p = dict(walk(ph), ua1=64, fa1=72)                          # hand on the shoulder ahead
        if ta < tf:
            figure(cv, x, p, -1, CROWD, 0.95*seg(tv, 0, 0.8), s=GS, heart='hollow', blindfold=BAND, width=11, glow_r=6)
        else:
            u = clamp((ta - tf)/1.5)
            if u >= 1: continue
            figure(cv, EDGE - V*1.5*u*(1 - 0.4*u), blend(p, dict(STAND, ua1=100, fa1=120, ua2=90, fa2=110), ease(u)), -1, CROWD,
                   0.95*(1 - seg(u, 0.35, 0.95)), s=GS, y=360*u*u, tilt=34*ease(u), heart='hollow', blindfold=BAND, glow_r=6)
    # you
    x, p, face = you_state(ta, T)
    heart_a = 0.15 + 0.35*seg(ta, t_off, t_off + 1.0) + 0.5*seg(ta, t_turn, t_in + 0.8)
    bf = BAND if ta < t_off + 0.15 else None
    J = figure(cv, x, p, face, P['main'], 1.0, s=GS, heart='light', heart_a=heart_a, blindfold=bf, width=11, glow_r=14)
    # the cloth: dangles from the hand, then drops to the floor and stays there
    if ta >= t_off + 0.15:
        t_land = t_off + 1.3
        u = seg(ta, t_off + 0.7, t_land)
        if u < 1: hx, hy = J['hands'][0]
        else:
            lx, lp, lf = you_state(t_land, T)
            hx, hy = fig_joints(lx, lp, lf, s=GS)['hands'][0]
        _cloth(cv, lerp(hx, hx - 10, u), lerp(hy, FLOOR - 4, u*u), u)

def _cloth(cv, x, y, u):
    if u < 1:
        pth = skia.Path(); pth.moveTo(x - 4, y); pth.cubicTo(x - 14, y + 14, x + 8, y + 26, x - 2, y + 40)
        cv.drawPath(pth, stroke(CLOTH, 0.95, 9))
    else:
        cv.drawRect(skia.Rect(x - 22, y - 3, x + 22, y + 4), fill(CLOTH, 0.95))

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    flare = sum(window(ta, fall_time(i, T) + 0.4, fall_time(i, T) + 1.4, 0.4) for i in range(N))
    fire_pit(cv, tv, EDGE, a=seg(tv, 0, 1.0), flare=min(1, flare), height=240)
