"""At-Talaq 65:2 (from وَمَن يَتَّقِ) – 65:3 — وَمَن يَتَّقِ ٱللَّهَ يَجْعَل لَّهُۥ مَخْرَجًا ۝ وَيَرْزُقْهُ مِنْ حَيْثُ لَا يَحْتَسِبُ …
Starts partway into ayah 2 (word 24, after the waqf ۚ). Cross-check: the shown part of 65:2 matches KFGQPC; the only
difference (ٱلْءَاخِرِ spelling) is in the omitted part. 65:3 matches. Ayat joined without a gap (AYAH_JOIN).
Concept (v2, Salim's notes): a narrow cell — the walls close in, a low ceiling. "You" pushes one wall, then the other,
and slumps, holding his head. A doorway of warm, flickering light opens in the left wall, labelled «طريق الحرام» —
a haram way out. He walks towards it and reaches for it… ومن يتق الله: he stops, lowers his hand and turns his back on it;
it goes dark. He goes down in sujood, and only then — on مخرجا — a doorway of light slowly opens in the solid right wall.
ويرزقه من حيث لا يحتسب: lights of provision come to him from behind. ومن يتوكل على الله فهو حسبه: he rises and walks
slowly into the doorway. إن الله بالغ أمره: the cell crumbles away into the open night. قد جعل الله لكل شيء قدرا: he kneels
in du'a, hands raised.
Words: 0 وَمَن 1 يَتَّقِ 2 ٱللَّهَ 3 يَجْعَل 4 لَّهُۥ 5 مَخْرَجًا 6 ۝٢ | 7 وَيَرْزُقْهُ 8 مِنْ 9 حَيْثُ 10 لَا 11 يَحْتَسِبُۚ |
       12 وَمَن 13 يَتَوَكَّلْ 14 عَلَى 15 ٱللَّهِ 16 فَهُوَ 17 حَسْبُهُۥٓۚ | 18 إِنَّ 19 ٱللَّهَ 20 بَٰلِغُ 21 أَمْرِهِۦۚ |
       22 قَدْ 23 جَعَلَ 24 ٱللَّهُ 25 لِكُلِّ 26 شَىْءٍ 27 قَدْرًا 28 ۝٣
"""
import math, random
from reelkit.kit import *

START_WORD = {2: 24}
AYAH_JOIN = (0.10, 0.04)            # no gap between the two ayat
TIMING_OVERRIDES = {}
LEAD_IN = 4.6                       # the cell closes in before the recitation

LW0, RW0 = (220, 360), (720, 860)   # final wall x-ranges (inner edges 360 / 720)
TOP = 1010                          # low ceiling
HAR_X = 290                         # the haram doorway, in the left wall
DOOR_X = 790                        # the true way out, in the right wall
STEP = 0.029
PUSH = dict(STAND, torso=16, th1=-10, sh1=-6, th2=14, sh2=8, ua1=84, fa1=78, ua2=78, fa2=72, head=-4)
HOLD_HEAD = dict(STAND, torso=10, ua1=120, fa1=258, ua2=114, fa2=252, head=16)

def walls(ta):
    """Walls close in during the opening."""
    u = ease(seg(ta, -4.6, -2.6))
    return (LW0[0] - 180*(1 - u), LW0[1] - 180*(1 - u)), (RW0[0] + 160*(1 - u), RW0[1] + 160*(1 - u)), TOP - 80*(1 - u)

def plan(T):
    t_turn = T[2] + 0.15                       # ٱللَّهَ — stops and turns away
    t_sj = t_turn + 1.0                        # down into sujood (approved motion)
    t_door0 = max(T[5] + 0.1, t_sj + 2.0)     # only once the forehead is on the ground does the door open, slowly
    t_door1 = t_door0 + 2.3
    t_up = max(T[7] + 1.6, t_door1 - 0.4)      # rises once the door is open
    return dict(t_turn=t_turn, t_sj=t_sj, t_door0=t_door0, t_door1=t_door1, t_up=t_up,
                t_walk0=T[12] + 0.2, t_walk1=T[17] + 0.8, t_fall0=T[18], t_fall1=T[21] + 0.8, t_kneel=T[22] + 0.4)

def you(ta, tv, T):
    q = plan(T)
    x, face, p = 540, 1, STAND
    # looks around as the walls close in
    if ta < -2.6:
        face = 1 if math.sin((ta + 4.6)*1.6) > 0 else -1
        face = math.tanh(4*math.sin((ta + 4.6)*1.6))
    # pushes the right wall…
    elif ta < -1.4:
        x = lerp(540, 600, seg(ta, -2.6, -2.1)); face = 1
        p = blend(walk((x - 540)*STEP), PUSH, seg(ta, -2.2, -1.9))
        x += 3*math.sin(ta*18)*seg(ta, -1.9, -1.5)
    # …then the left wall
    elif ta < -0.2:
        face = lerp(1, -1, seg(ta, -1.4, -1.0))
        x = lerp(600, 480, seg(ta, -1.0, -0.6))
        p = blend(STAND, walk((600 - x)*STEP), seg(ta, -1.0, -0.9) * (1 - seg(ta, -0.7, -0.6)))
        p = blend(p, PUSH, seg(ta, -0.6, -0.4))
    else:
        x, face = 480, -1
        # gives up: steps back to the middle, holds his head
        x = lerp(480, 540, seg(ta, -0.2, 0.3))
        face = lerp(-1, 1, seg(ta, -0.2, 0.2))
        p = blend(PUSH, HOLD_HEAD, seg(ta, -0.2, 0.4))
        # the haram door glows behind him: he turns and walks towards it, reaching out
        face = lerp(face, -1, seg(ta, T[0] + 0.1, T[0] + 0.7))
        u = seg(ta, T[0] + 0.6, T[2])
        x = lerp(x, 430, u)
        p = blend(p, STAND, seg(ta, T[0] + 0.2, T[0] + 0.7))
        p = blend(p, walk((540 - x)*STEP), seg(ta, T[0] + 0.6, T[0] + 0.8) * (1 - seg(ta, T[2] - 0.3, T[2])))
        p = blend(p, dict(STAND, ua1=80, fa1=84, head=-4), seg(ta, T[1], T[2]) * (1 - seg(ta, q['t_turn'] + 0.1, q['t_turn'] + 0.6)))
        # ومن يتق الله — lowers the hand, turns his back on it
        face = lerp(face, 1, seg(ta, q['t_turn'] + 0.2, q['t_turn'] + 0.9))
        if ta >= q['t_sj']:
            p = sujood_motion(ta, q['t_sj'], q['t_up'], down=1.9, up=1.8, end=STAND)
        if ta >= q['t_walk0']:                                  # tawakkul: a slow walk into the doorway
            u = seg(ta, q['t_walk0'], q['t_walk1'])
            x = lerp(430, DOOR_X, u)
            p = blend(STAND, walk((x - 430)*STEP), seg(ta, q['t_walk0'], q['t_walk0'] + 0.3) * (1 - seg(ta, q['t_walk1'] - 0.4, q['t_walk1'])))
        if ta >= q['t_kneel']:                                  # the end: kneel in du'a, hands raised
            p = blend(STAND, CROUCH, seg(ta, q['t_kneel'], q['t_kneel'] + 0.7))
            p = blend(p, dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['t_kneel'] + 0.6, q['t_kneel'] + 1.5))
    return x, p, face

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    sky(cv); stars(cv, tv, a=0.35 + 0.65*seg(ta, q['t_fall0'], q['t_fall1']))
    floor_line(cv)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    LW, RW, top = walls(ta)
    fall = seg(ta, q['t_fall0'], q['t_fall1'])
    dw = 120*ease(seg(ta, q['t_door0'], q['t_door1']))
    da = seg(ta, q['t_door0'], q['t_door0'] + 1.0)
    # the open world glows beyond the door once it opens
    cv.drawOval(skia.Rect(RW[1] - 60, FLOOR - 460, W + 220, FLOOR + 60), glow(P['teal'], 0.45*da*(1 - fall), 80))
    # the cell
    wa = 1 - fall
    cv.drawRect(skia.Rect(LW[1], top, RW[0], FLOOR), fill((6, 8, 14), 0.6*wa))
    cv.save(); cv.translate(0, -50*fall)
    stone_wall(cv, LW[0], LW[1], top, wa)
    stone_wall(cv, RW[0], RW[1], top, wa, door=(DOOR_X, dw, da))
    cv.drawRect(skia.Rect(LW[0], top - 30, RW[1], top), fill(WALL, wa))
    cv.drawRect(skia.Rect(LW[0], top - 30, RW[1], top), stroke(WALL_E, 0.8*wa, 3))
    cv.restore()
    if 0 < fall < 1:                                             # crumbling away
        rnd = random.Random(12)
        for j in range(90):
            pick = rnd.random()
            x0 = rnd.uniform(*LW) if pick < 0.35 else rnd.uniform(*RW) if pick < 0.7 else rnd.uniform(LW[0], RW[1])
            y0 = rnd.uniform(top, FLOOR) if pick < 0.7 else rnd.uniform(top - 30, top)
            d = fall*(0.6 + 0.4*rnd.random())
            cv.drawRect(skia.Rect(x0, y0 - 160*d, x0 + 7, y0 - 160*d + 7), fill(WALL_E, (1 - fall)*0.9))
    # the haram way out
    ha = seg(ta, -0.3, 0.6) * (1 - seg(ta, q['t_turn'] + 0.3, q['t_turn'] + 1.3))
    tempting_door(cv, tv, HAR_X, 100*ease(seg(ta, -0.3, 0.5)), ha*wa, label='طريق الحرام')
    # the true way out
    door_light(cv, DOOR_X, dw, da*(1 - fall), tv, spill_dir=-1)
    path_light(cv, 120, W - 60, fall)
    rising_light(cv, tv, DOOR_X - 260, DOOR_X + 150, amount=0.4*da + 0.6*fall)
    aura(cv, DOOR_X - 380, DOOR_X + 200, 0.4*da + 0.5*fall)
    # "you"
    x, p, face = you(ta, tv, T)
    heart_a = 0.2 + 0.3*seg(ta, q['t_turn'], q['t_sj']) + 0.5*seg(ta, T[7], T[11] + 1)
    J = figure(cv, x, p, face, P['main'], heart='light', heart_a=heart_a, width=12, glow_r=12)
    # من حيث لا يحتسب — provision from behind him, where he wasn't looking
    hx, hy = J['heart']
    for j in range(5):
        t0 = T[7] + 0.2 + j*0.6
        u = seg(ta, t0, t0 + 2.2)
        if 0 < u < 1:
            sx, sy = 380 + 30*j, 1060 + 20*(j % 2)
            ox = lerp(sx, hx, ease(u)) + 26*math.sin(u*math.pi + j)
            oy = lerp(sy, hy, ease(u)) - 40*math.sin(u*math.pi)
            light_orb(cv, ox, oy, a=math.sin(u*math.pi)**0.5, r=10, tv=tv)
