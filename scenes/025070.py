"""Al-Furqan 25:70 — إِلَّا مَن تَابَ وَءَامَنَ وَعَمِلَ عَمَلًا صَٰلِحًا فَأُو۟لَٰٓئِكَ يُبَدِّلُ ٱللَّهُ سَيِّـَٔاتِهِمْ حَسَنَٰتٍ ۗ وَكَانَ ٱللَّهُ غَفُورًا رَّحِيمًا
Concept: your sins are a trail of dark stones behind you. You repent, believe, prostrate — and Allah turns every one of
those stones into a flower of light. The whole world goes from night to dawn.
 frame 1 · إلا       close and moving: "you" walks tired through a dark wasteland; each step drops a dark stone (red ember flash)
 من تاب              he stops, turns around, the camera pulls back: a long trail of dark stones behind him. Head down.
 وآمن                his heart lights up.
 وعمل عملا صالحا     he goes down into sujood (approved motion) and holds.
 فأولئك              he rises into kneeling du'a; teal cracks start to glow inside the stones.
 يبدل الله سيئاتهم حسنات  nearest stone first, each stone cracks open into a glowing flower; the world turns to dawn, grass and
                     flowers spread, the hills go green, the sun rises over his old path.
 وكان الله غفورا رحيما  he stays in du'a, hands raised, facing the sunrise over the flowers; light drifts down.
Words: 0 إلا 1 من 2 تاب 3 وآمن 4 وعمل 5 عملا 6 صالحا 7 فأولئك 8 يبدل 9 الله 10 سيئاتهم 11 حسنات 12 وكان 13 الله 14 غفورا 15 رحيما
"""
import math, random
from reelkit.kit import *
from reelkit.kit import _stone_path

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 4.6
END_CTA = 'أرسلها لشخص يظن أن ذنوبه أكبر من أن تُغفر'

X_STOP = 790
SPEED = 135.0
STONES = [70 + i*58 for i in range(12)]          # 70 … 708: the trail behind him
SUN_X = 300
RED = (210, 90, 70)

def plan(T):
    return dict(t_stop=T[2] - 0.1, t_turn=T[2] + 0.2, t_heart=T[3] + 0.1, t_sj=T[4] + 0.2, t_up=T[7] + 0.6,
                t_glow=T[7] + 0.4, t_bdl=T[8] + 0.1, w0=T[8] + 0.3, w1=T[11] + 1.4)

def fig_x(ta, q):
    return X_STOP - max(0.0, q['t_stop'] - ta)*SPEED

def stone_appear(i, ta, q):
    """Stones ahead of his start position are dropped as he walks past them."""
    x0 = fig_x(-1.0, q)
    if STONES[i] < x0 - 30: return 1.0
    t_pass = q['t_stop'] - (X_STOP - (STONES[i] + 34))/SPEED
    return seg(ta, t_pass, t_pass + 0.28)

def stone_turn(i, q):
    """When stone i turns into a flower: nearest to him first."""
    k = len(STONES) - 1 - i
    return q['t_bdl'] + 0.25 + k*0.33

def world_u(ta, q):
    return ease(seg(ta, q['w0'], q['w1']))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = world_u(ta, q)
    dawn_sky(cv, tv, u, sun_x=SUN_X)
    hills(cv, u)
    near_slopes(cv, u, left=170, right=960, h=130)
    for (x, y, s0) in ((95, FLOOR - 95, 0.0), (1000, FLOOR - 80, 0.0), (470, FLOOR - 160, 0.0)):
        round_tree(cv, x, y, 0.6*ease(seg(u, 0.35 + s0, 0.9)), leaf=(98, 168, 116))
    light_rain(cv, tv, a=0.6*seg(ta, T[12], T[13]), n=50)

def _stone(cv, i, x, a, crack, tv):
    r = 17 + (i*7 % 9)
    y = FLOOR - r*0.72
    cv.drawPath(_stone_path(x, y + 3, r*1.05, i + 40), fill((6, 8, 12), 0.5*a))
    cv.drawPath(_stone_path(x, y, r, i + 40), fill((44, 46, 56), a))
    cv.drawPath(_stone_path(x, y, r, i + 40), stroke((80, 84, 98), a, 2))
    if crack > 0:
        rnd = random.Random(300 + i); p = skia.Path()
        for kk in range(4):
            p.moveTo(x, y); p.lineTo(x + rnd.uniform(-r, r)*0.9*crack, y + rnd.uniform(-r, r)*0.8*crack)
        cv.drawPath(p, glow(P['teal'], 0.9*crack*a, 5)); cv.drawPath(p, stroke((228, 252, 244), crack*a, 1.8))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    x = fig_x(ta, q)
    # camera: close on him while he walks, pull back when he turns to see the trail
    # walk (close) → reveal the trail → close on the sujood → wide for the change → slow push-in on the du'a
    z, cx = 1.55, x - 60
    for (t0, t1, z1, c1) in ((q['t_turn'], q['t_turn'] + 1.8, 1.0, W/2),
                             (q['t_sj'], q['t_up'] + 0.6, 1.3, X_STOP - 170),
                             (q['t_bdl'] - 0.4, q['t_bdl'] + 1.4, 1.0, W/2),
                             (T[12], T[15] + 4.0, 1.24, X_STOP - 210)):
        v = ease(seg(ta, t0, t1)); z, cx = lerp(z, z1, v), lerp(cx, c1, v)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)
    # the trail: dark stones → glowing flowers
    for i, sx in enumerate(STONES):
        ap = stone_appear(i, ta, q)
        if ap <= 0: continue
        tt = stone_turn(i, q)
        crack = max(0.25*seg(ta, q['t_glow'] + 0.1*i, q['t_glow'] + 1.2 + 0.1*i), seg(ta, tt - 0.35, tt))
        gone = seg(ta, tt, tt + 0.35)
        drop = 1 - ease(ap)
        if gone < 1:                                                  # each sin smoulders red until it is changed
            ember = (1 - crack)*(1 - gone)*min(1, ap*2)*(0.75 + 0.25*math.sin(tv*2.2 + i*1.7))
            if ember > 0.02:
                cv.drawOval(skia.Rect(sx - 44, FLOOR - 26, sx + 44, FLOOR + 12), glow(RED, 0.42*ember, 16))
            cv.save(); cv.translate(0, -90*drop)
            _stone(cv, i, sx, (1 - gone)*min(1, ap*3), crack, tv); cv.restore()
        fl = window(ta, q['t_stop'] - (X_STOP - (sx + 34))/SPEED + 0.22, q['t_stop'] - (X_STOP - (sx + 34))/SPEED + 0.9, 0.2) \
            if sx >= fig_x(-1.0, q) - 30 else 0
        if fl > 0:                                                   # red ember flash + sparks where the sin lands
            cv.drawCircle(sx, FLOOR - 8, 60, glow(RED, 0.7*fl, 20))
            rnd = random.Random(500 + i); f2 = 1 - fl
            for kk in range(9):
                vx, vy = rnd.uniform(-70, 70), rnd.uniform(-120, -40)
                cv.drawCircle(sx + vx*f2, FLOOR - 10 + vy*f2 + 160*f2*f2, 2.6, fill((255, 150, 100), 0.9*fl))
        if gone > 0:
            for kk in range(8):                                       # shell bursts into light
                ang = kk*0.785 + i; d = 50*ease(gone)
                cv.drawCircle(sx + math.cos(ang)*d, FLOOR - 16 + math.sin(ang)*d*0.6 - 30*gone, 3, fill((228, 252, 244), 0.9*(1 - gone)))
            g = ease(seg(ta, tt + 0.05, tt + 0.9))
            cv.save(); cv.translate(sx, FLOOR); cv.scale(1.7, 1.7); cv.translate(-sx, -FLOOR)
            glow_flower(cv, sx, FLOOR, g, 1.0, tv, FLOWER_COLS[i % len(FLOWER_COLS)], i)
            cv.restore()
            if g > 0: cv.drawCircle(sx, FLOOR - 60, 60, glow((250, 230, 180), 0.25*g*(0.8 + 0.2*math.sin(tv*2 + i)), 30))
    # the ground blooms outward from him, behind the flowers of the trail
    garden(cv, tv, 1.3*world_u(ta, q), ox=X_STOP, seed=8, n=60, spread=0.7, x0=-120, x1=W + 120)
    ra = seg(ta, T[12], T[13])                                        # light rising from the flowers
    if ra > 0:
        rnd = random.Random(77)
        for kk in range(26):
            sx = rnd.choice(STONES) + rnd.uniform(-20, 20); sp = rnd.uniform(40, 80); ph = rnd.random()
            yy = FLOOR - 40 - ((tv*sp + ph*400) % 400)
            cv.drawCircle(sx + 8*math.sin(tv + kk), yy, 2.4, fill((255, 240, 200), 0.8*ra*math.sin(math.pi*(FLOOR - 40 - yy)/400)))
    # "you"
    face = 1.0 if ta < q['t_turn'] else lerp(1.0, -1.0, ease(seg(ta, q['t_turn'], q['t_turn'] + 0.7)))
    if ta < q['t_stop']:
        p = walk(x*0.032)
        p = dict(p, torso=p['torso'] + 9, head=14)                    # tired, head low
    else:
        p = blend(dict(walk(X_STOP*0.032), torso=14, head=14), STAND, seg(ta, q['t_stop'], q['t_stop'] + 0.35))
        regret = dict(STAND, torso=8, head=30, ua1=26, fa1=140, ua2=-6, fa2=-2)   # head down, hand to the chest
        p = blend(p, regret, seg(ta, q['t_turn'] + 0.5, q['t_turn'] + 1.2))
        p = blend(p, dict(regret, head=6), seg(ta, q['t_heart'], q['t_heart'] + 0.8))
        if ta >= q['t_sj']:
            p = sujood_motion(ta, q['t_sj'], q['t_up'], down=1.9, up=1.7, start=dict(regret, head=6))
            p = dict(p, fa1=p['fa1'] + 3*math.sin(tv*1.6)*seg(ta, q['t_up'] + 1.7, q['t_up'] + 2.5),
                     fa2=p['fa2'] + 3*math.sin(tv*1.6)*seg(ta, q['t_up'] + 1.7, q['t_up'] + 2.5))
    ha = 0.25 + 0.75*seg(ta, q['t_heart'], q['t_heart'] + 0.7)
    figure(cv, x, p, face, P['main'], 1.0, heart='light', heart_a=ha, width=12, glow_r=11)
    cv.restore()
