"""Az-Zumar 39:53 — قُلْ يَٰعِبَادِىَ ٱلَّذِينَ أَسْرَفُوا۟ عَلَىٰٓ أَنفُسِهِمْ لَا تَقْنَطُوا۟ مِن رَّحْمَةِ ٱللَّهِ …
Concept: "you" walks in bent under a load of dark stones (sins). On أسرفوا على أنفسهم more stones fall onto the load; he
slows, stops and sinks to his knees, head down (despair). On لا تقنطوا a beam of light descends on him and he slowly lifts
his head (من رحمة الله). On إن الله he goes down into sujood; on يغفر the stones crack with light, and on الذنوب جميعا they
crumble one by one into rising teal light until none is left. On إنه هو الغفور الرحيم he rises into kneeling du'a, hands
raised, heart full of light.
Words: 0 ۞ 1 قُلْ 2 يَٰعِبَادِىَ 3 ٱلَّذِينَ 4 أَسْرَفُوا۟ 5 عَلَىٰٓ 6 أَنفُسِهِمْ | 7 لَا 8 تَقْنَطُوا۟ 9 مِن 10 رَّحْمَةِ 11 ٱللَّهِۚ |
       12 إِنَّ 13 ٱللَّهَ 14 يَغْفِرُ 15 ٱلذُّنُوبَ 16 جَمِيعًاۚ | 17 إِنَّهُۥ 18 هُوَ 19 ٱلْغَفُورُ 20 ٱلرَّحِيمُ
"""
import math
from reelkit.kit import *

TIMING_OVERRIDES = {}
X0, X = 60, 520          # walks in from the left, stops at X
FACE = 1
STEP = 0.029             # walk phase per px at scale SC (feet planted)
N_START = 3              # stones he is already carrying

BENT = dict(torso=24, head=22)                       # weighed down
KNEEL_LOOK = dict(KNEEL_REST, torso=2, head=-16)     # kneeling, looking up at the light

def walk_dist(ta, T):
    """Walk slows to a stop at X by أنفسهم (heavier with every stone)."""
    t0, t1 = -0.6, T[6] + 0.2
    u = clamp((ta - t0)/(t1 - t0))
    return (X - X0)*(1 - (1 - u)**2)

def stone_times(T):
    """When each extra stone lands: spread over أَسْرَفُوا عَلَىٰٓ أَنفُسِهِمْ."""
    n = len(BURDEN) - N_START
    a, b = T[4] - 0.2, T[6] + 0.9
    return [a + (b - a)*j/(n - 1) for j in range(n)]

def times(T):
    t_kneel = T[6] + 0.4                 # sinks to his knees after أنفسهم
    t_beam = T[7] - 0.1                  # لا تقنطوا — light descends
    t_look = T[8]                        # lifts his head
    t_sj = T[12] + 0.1                   # إن الله — into sujood
    t_crack = T[14]                      # يغفر — stones crack
    t_b0, t_b1 = T[15], T[16] + 0.6      # الذنوب جميعا — crumble one by one
    t_up = T[17] - 0.1                   # إنه هو الغفور الرحيم — rise into du'a
    return t_kneel, t_beam, t_look, t_sj, t_crack, t_b0, t_b1, t_up

def pose(ta, T):
    t_kneel, t_beam, t_look, t_sj, t_crack, t_b0, t_b1, t_up = times(T)
    d = walk_dist(ta, T)
    walking = 1 - seg(ta, T[6] - 0.3, T[6] + 0.3)
    p = blend(STAND, walk(d*STEP), walking)
    p = dict(p, torso=p['torso'] + BENT['torso'], head=BENT['head'])
    # sink to the knees (through a crouch — never blend stand↔kneel directly)
    p = blend(p, dict(CROUCH, torso=34, head=24), seg(ta, t_kneel, t_kneel + 0.8))
    p = blend(p, KNEEL_SAD, seg(ta, t_kneel + 0.7, t_kneel + 1.6))
    # hope: lift the head towards the light
    p = blend(p, KNEEL_LOOK, seg(ta, t_look, t_look + 2.2))
    # into sujood from kneeling: upright kneel → forehead down (the last stages of to_sujood)
    p = blend(p, KNEEL_UP, seg(ta, t_sj, t_sj + 0.8))
    p = blend(p, SUJOOD, seg(ta, t_sj + 0.7, t_sj + 2.0))
    # rise straight into kneeling du'a with hands raised (approved ending)
    if ta >= t_up: p = from_sujood(ta, t_up, dur=1.8)
    return X0 + d, p

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    sky(cv); stars(cv, tv, a=0.6 + 0.4*seg(ta, T[12], T[17]))
    floor_line(cv)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    t_kneel, t_beam, t_look, t_sj, t_crack, t_b0, t_b1, t_up = times(T)
    # heaviness: a dark cloud gathers with the sins and clears with the mercy
    cl = seg(ta, T[3], T[6]) * (1 - seg(ta, t_beam, T[11] + 0.5))
    dark_cloud(cv, X + 40, 960, a=cl, w=420, tv=tv)
    # رحمة الله — a beam descends on him
    bm = seg(ta, t_beam, T[10] + 0.4)
    light_beam(cv, X, bm*(0.8 + 0.4*seg(ta, t_up, t_up + 2.0)), w=220 + 60*seg(ta, t_up, t_up + 2.0))
    rising_light(cv, tv, X - 170, X + 170, amount=0.5*bm + 0.6*seg(ta, t_b0, t_b1 + 1.0))
    aura(cv, X - 320, X + 320, 0.3*bm + 0.6*seg(ta, t_up, t_up + 2.0))
    # "you"
    x, p = pose(ta, T)
    heart_a = 0.1 + 0.2*bm + 0.7*seg(ta, t_b0, t_up + 1.5)
    J = figure(cv, x, p, FACE, P['main'], heart='light', heart_a=heart_a, width=12, glow_r=12)
    # the stones
    st = stone_times(T)
    n = len(BURDEN)
    appear = [1.0]*N_START + [seg(ta, t - 0.5, t) for t in st]
    crack = [seg(ta, t_crack + 0.08*i, t_crack + 0.08*i + 0.6) for i in range(n)]
    order = sorted(range(n), key=lambda i: -BURDEN[i][1])          # outermost stones go first
    gone = [0.0]*n
    for r, i in enumerate(order):
        t0 = t_b0 + (t_b1 - t_b0 - 1.0)*r/(n - 1)
        gone[i] = seg(ta, t0, t0 + 1.2)
    burden_stones(cv, J, FACE, tv, appear, crack, gone)
