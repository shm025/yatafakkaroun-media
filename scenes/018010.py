"""Al-Kahf 18:10 (Friday reel) — إِذْ أَوَى ٱلْفِتْيَةُ إِلَى ٱلْكَهْفِ فَقَالُوا۟ رَبَّنَآ ءَاتِنَا مِن لَّدُنكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا
 frame 1 · إذ أوى الفتية   bright, close, moving: four young men running across rocky ground at night, glancing back;
                          behind them a dark city under a harsh red glow, grey figures with torches far away.
 إلى الكهف                they reach a mountain and disappear into the dark mouth of a cave.
 فقالوا ربنا              inside the cave they kneel together and raise their hands in du'a.
 آتنا من لدنك رحمة        light pours down through a crack in the cave roof; a soft glow fills the cave; hearts light up.
 وهيئ لنا من أمرنا رشدا   a path of light spreads across the cave floor towards the cave mouth.
 ending                   a Jum'ah reminder card: «اليوم الجمعة… لا تنسَ قراءة سورة الكهف» + «أضاء له من النور ما بين الجمعتين».
(The youths of the cave are not prophets, so they may be shown.)
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {}
LEAD_IN = 0.25
FADE_IN = 0
TAIL = 6.0
END_CTA = 'أرسلها لمن تحب… ليقرأ الكهف اليوم'

N = 4
SCALES = [1.0, 0.95, 1.03, 0.97]
CAVE_X = 820                     # centre of the cave mouth (outside view)
MOUTH_W, MOUTH_H = 150, 250
RUN_SPEED = 175.0
IN_X = [235, 370, 505, 640]      # kneeling positions inside the cave
RED = (200, 80, 56)

def plan(T):
    return dict(t_enter=T[4] + 0.2, t_cut0=T[4] + 1.1, t_cut1=T[5] + 0.3, t_kneel=T[5] + 0.6, t_dua=T[6] - 0.2,
                t_light=T[10] - 0.6, t_path=T[11] + 0.2, t_card=T[15] + 2.0)

def run_x(i, ta, q):
    """x of runner i: running right, arriving at the cave mouth around الكهف."""
    lead = CAVE_X - (q['t_enter'] - ta)*RUN_SPEED
    return lead - i*118

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    cut = seg(ta, q['t_cut0'], q['t_cut1'])
    sky(cv); stars(cv, tv, a=0.7)

def _outside(cv, ta, tv, T, q):
    lead = run_x(0, ta, q)
    u = ease(seg(ta, 0.6, 3.2))
    z = lerp(1.55, 1.0, u)
    cx = lerp(lead - 120, W/2, u); cy = lerp(FLOOR - 230, FLOOR - 300, u)
    cv.save(); cv.translate(W/2, FLOOR - 300); cv.scale(z, z); cv.translate(-cx, -cy)
    # the dark city behind them, under a harsh red glow
    cv.drawCircle(-80, FLOOR - 60, 520, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (-80, FLOOR - 60), 520, [C(RED, 0.45), C(RED, 0.12), C(RED, 0)], [0, 0.5, 1])))
    rnd = random.Random(7); x = -500
    sk = skia.Path(); sk.moveTo(x, FLOOR)
    while x < 260:
        w = rnd.uniform(40, 80); h = rnd.uniform(90, 230)
        sk.lineTo(x, FLOOR - h); sk.lineTo(x + w, FLOOR - h); x += w
    sk.lineTo(x, FLOOR); sk.close()
    cv.drawPath(sk, fill((20, 18, 24), 1)); cv.drawPath(sk, stroke((90, 50, 46), 0.7, 2))
    # pursuers with torches, far behind
    for j in range(4):
        px = -470 + j*48 + (ta + 0.25)*55
        figure(cv, px, dict(walk((ta + j)*3.0), torso=6), 1, P['heed'], 0.6, s=0.6, y=-36, width=10, glow_r=3, heart='hollow')
        tx, ty = px + 18, FLOOR - 36 - 0.6*190
        fl = 0.8 + 0.2*math.sin(tv*13 + j)
        cv.drawCircle(tx, ty, 16*fl, glow((255, 150, 70), 0.7, 10)); cv.drawCircle(tx, ty, 5, fill((255, 210, 140), 1))
    # the mountain with the cave
    m = skia.Path(); m.moveTo(CAVE_X - 230, FLOOR + 2); m.lineTo(CAVE_X - 160, FLOOR - 230); m.lineTo(CAVE_X - 60, FLOOR - 380)
    m.lineTo(CAVE_X + 80, FLOOR - 470); m.lineTo(CAVE_X + 260, FLOOR - 400); m.lineTo(W + 400, FLOOR - 330); m.lineTo(W + 400, FLOOR + 2); m.close()
    cv.drawPath(m, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR - 470), (0, FLOOR)], [C((44, 50, 66), 1), C((20, 24, 34), 1)])))
    cv.drawPath(m, stroke((100, 108, 130), 0.9, 3))
    cv.drawPath(door_path(CAVE_X, MOUTH_W, MOUTH_H), fill((4, 5, 9), 1))
    cv.drawPath(door_path(CAVE_X, MOUTH_W, MOUTH_H), stroke((70, 78, 96), 0.9, 3))
    floor_line(cv, -500, W + 400)
    # the runners
    for i in range(N):
        x = run_x(i, ta, q)
        if x > CAVE_X + 20: continue
        a = 1 - seg(x, CAVE_X - 40, CAVE_X + 15)                     # swallowed by the cave's darkness
        look = window(ta, 0.4 + 0.5*i, 1.4 + 0.5*i, 0.25)              # glancing back
        p = run(x*0.022/SCALES[i])
        p = dict(p, head=p['head'] - 30*look, torso=p['torso'] - 10*look)
        figure(cv, x, p, 1, P['main'], a, s=SC*SCALES[i], heart='light', heart_a=0.35, width=12, glow_r=11)
        if x < CAVE_X - 40:                                            # dust kicked up
            for d in range(3):
                uu = ((tv*3 + d*0.33 + i*0.2) % 1)
                cv.drawCircle(x - 20 - 50*uu, FLOOR - 8 - 18*uu, 2.5, fill(DUST, 0.6*(1 - uu)*a))
    cv.restore()

def _inside(cv, ta, tv, T, q, a):
    if a <= 0.01: return
    cv.save()
    v = ease(seg(ta, q['t_cut0'], q['t_card']))
    z = lerp(1.0, 1.12, v)
    cv.translate(W/2, FLOOR - 300); cv.scale(z, z); cv.translate(-W/2, -(FLOOR - 300))
    cv.drawRect(skia.Rect(-200, 0, W + 200, H), fill((8, 10, 16), a))
    # cave mouth on the right: the night outside
    mouth = door_path(990, 170, 330)
    cv.drawPath(mouth, fill((22, 28, 46), a))
    cv.save(); cv.clipPath(mouth, skia.ClipOp.kIntersect, True)
    rnd = random.Random(1)
    for j in range(20):
        cv.drawCircle(rnd.uniform(900, 1080), rnd.uniform(FLOOR - 330, FLOOR - 60), rnd.uniform(0.8, 1.8), fill((220, 230, 245), 0.7*a))
    cv.restore()
    # rock walls + ceiling with a crack of sky
    rock = skia.Path(); rock.moveTo(-200, 0); rock.lineTo(W + 200, 0); rock.lineTo(W + 200, FLOOR + 400); rock.lineTo(-200, FLOOR + 400); rock.close()
    hollow = skia.Path(); hollow.moveTo(60, FLOOR + 2)
    hollow.cubicTo(30, 1000, 220, 880, 520, 870); hollow.cubicTo(800, 860, 960, 940, 1000, 1040)
    hollow.lineTo(1080, 1060); hollow.lineTo(1080, FLOOR + 2); hollow.close()
    walls = skia.Op(rock, hollow, skia.PathOp.kDifference_PathOp) or rock
    walls = skia.Op(walls, mouth, skia.PathOp.kDifference_PathOp) or walls
    cv.drawPath(walls, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, 800), (0, FLOOR)], [C((36, 40, 54), a), C((22, 25, 36), a)])))
    cv.drawPath(hollow, stroke((90, 98, 120), 0.8*a, 3))
    lt = 0.35*ease(seg(ta, T[7] + 0.2, T[7] + 1.8)) + 0.65*ease(seg(ta, q['t_light'], q['t_light'] + 1.2))   # آتنا: a first thin ray · رحمة: full light
    crack = skia.Path(); crack.moveTo(490, 872); crack.lineTo(505, 858); crack.lineTo(540, 862); crack.lineTo(560, 870); crack.close()
    cv.drawPath(crack, fill((200, 225, 240), (0.35 + 0.65*lt)*a))
    # رحمة — light pours down through the crack
    if lt > 0:
        beam = skia.Path(); beam.moveTo(495, 866); beam.lineTo(555, 866); beam.lineTo(720, FLOOR); beam.lineTo(240, FLOOR); beam.close()
        cv.drawPath(beam, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(0, 866), (0, FLOOR)], [C((225, 250, 242), 0.55*lt*a), C(P['teal'], 0.18*lt*a)])))
        cv.drawCircle(480, FLOOR - 80, 420, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (480, FLOOR - 80), 420, [C(P['teal'], 0.28*lt*a), C(P['teal'], 0.08*lt*a), C(P['teal'], 0)], [0, 0.5, 1])))
        rnd = random.Random(3)
        for j in range(30):
            uu = ((tv*0.12 + j*0.033) % 1)
            px = lerp(525, rnd.uniform(260, 700), uu); py = lerp(870, FLOOR - 10, uu)
            cv.drawCircle(px, py, 2.2, fill((235, 250, 245), 0.8*math.sin(uu*math.pi)*lt*a))
    # رشدا — a path of light towards the cave mouth
    pa = ease(seg(ta, q['t_path'], q['t_path'] + 3.0))
    if pa > 0:
        path_light(cv, IN_X[0] - 40, lerp(IN_X[0] - 40, 980, pa), pa*a)
        cv.drawLine(IN_X[-1] + 40, FLOOR, lerp(IN_X[-1] + 40, 990, pa), FLOOR, glow_stroke(P['teal'], 0.7*pa*a, 10, 10))
    floor_line(cv, 60, 1000)
    # the youths: walk in from the left, kneel, du'a
    for i in range(N):
        xi = IN_X[i]
        ent = seg(ta, q['t_cut0'] + 0.1*i, q['t_kneel'] + 0.1*i)
        x = lerp(xi - 260, xi, ease(ent))
        p = blend(walk((x - xi)*0.03), STAND, seg(ent, 0.8, 1.0))
        p = blend(p, CROUCH, seg(ta, q['t_kneel'] + 0.1*i + 0.1, q['t_kneel'] + 0.1*i + 0.6))
        p = blend(p, KNEEL_REST, seg(ta, q['t_kneel'] + 0.1*i + 0.5, q['t_kneel'] + 0.1*i + 1.2))
        dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6 + i), fa2=145 + 3*math.sin(tv*1.6 + i))
        p = blend(p, dua, seg(ta, q['t_dua'] + 0.08*i, q['t_dua'] + 0.08*i + 0.7))
        ha = 0.3 + 0.7*seg(ta, q['t_light'] + 0.3 + 0.15*i, q['t_light'] + 1.0 + 0.15*i)
        figure(cv, x, p, 1, P['main'], a, s=SC*SCALES[i], heart='light', heart_a=ha, width=12, glow_r=11)
    cv.restore()

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    cut = seg(ta, q['t_cut0'], q['t_cut1'])
    if cut < 1: _outside(cv, ta, tv, T, q)
    _inside(cv, ta, tv, T, q, cut)

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    ca = seg(ta, q['t_card'], q['t_card'] + 0.8)
    if ca <= 0: return
    y0, y1 = 1440, 1668
    panel = skia.RRect.MakeRectXY(skia.Rect(90, y0, W - 90, y1), 34, 34)
    cv.drawRRect(panel, fill((8, 12, 20), 0.88*ca))
    cv.drawRRect(panel, glow_stroke(P['teal'], 0.45*ca, 3, 8)); cv.drawRRect(panel, stroke(P['teal'], 0.75*ca, 2))
    draw_text_center(cv, text_image('اليوم الجمعة', 58, (230, 250, 244)), W/2, y0 + 58, ca)
    draw_text_center(cv, text_image('لا تنسَ قراءة سورة الكهف', 48, (225, 232, 240)), W/2, y0 + 128, ca)
    draw_text_center(cv, text_image('«أضاء له من النور ما بين الجمعتين»', 32, (150, 205, 192)), W/2, y0 + 190, ca*seg(ta, q['t_card'] + 0.5, q['t_card'] + 1.2))
