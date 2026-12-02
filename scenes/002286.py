"""Al-Baqarah 2:286 (the whole ayah — Salim: never cut an ayah in the middle)
لَا يُكَلِّفُ ٱللَّهُ نَفْسًا إِلَّا وُسْعَهَا … أَنتَ مَوْلَىٰنَا فَٱنصُرْنَا عَلَى ٱلْقَوْمِ ٱلْكَٰفِرِينَ
One continuous arc:
 frame 1 · لا يكلف الله   close-up: "you" buckling under an enormous dark load; drops to one knee; camera pulls back.
 نفسا إلا وسعها           a dashed teal outline on his back (what he can carry); the load shrinks to fit it; he rises.
 لها ما كسبت…اكتسبت       he walks on carrying it; each step lights up and its light rises into his heart.
 ربنا لا تؤاخذنا إن نسينا أو أخطأنا   he sets the load down and kneels in du'a; dark marks appear in his trail
                          (his forgetting and his mistakes).
 ربنا ولا تحمل علينا إصرا كما حملته على الذين من قبلنا   heavy chains with weights lower towards him and stop above his
                          du'a; far away, dim figures of those before walk bent under chains and loads; the chains rise away.
 ربنا ولا تحملنا ما لا طاقة لنا به   the ghost of the first huge load looms behind him again — and dissolves.
 واعف عنا واغفر لنا وارحمنا   sujood. عفو: the dark marks in his trail turn into light. مغفرة: a soft light covers him.
                          رحمة: gentle light falls like rain.
 أنت مولانا فانصرنا على القوم الكافرين   he rises into kneeling du'a, hands raised; dawn breaks on the horizon.
Word times are set by hand from Alafasy's pauses (auto-timing drifted up to ~2 s).
"""
import math, random
from reelkit.kit import *

TIMING_OVERRIDES = {6: 5.25, 7: 5.75, 8: 6.05, 9: 6.9, 10: 7.5, 11: 7.8,
                    12: 9.6, 13: 10.9, 14: 11.65, 15: 13.75, 16: 14.75, 17: 17.15, 18: 17.9,
                    19: 19.2, 20: 20.75, 21: 21.0, 22: 22.1, 23: 23.9, 24: 25.05, 25: 25.65, 26: 26.9, 27: 27.55, 28: 28.75, 29: 29.05,
                    30: 30.6, 31: 32.1, 32: 32.5, 33: 33.9, 34: 34.3, 35: 34.85, 36: 35.45, 37: 35.95,
                    38: 37.0, 39: 38.2, 40: 39.35, 41: 40.0, 42: 40.6,
                    43: 41.9, 44: 43.15, 45: 44.55, 46: 47.0, 47: 47.5, 48: 48.35}
LEAD_IN = 0.25
FADE_IN = 0
END_CTA = 'آية كل يوم… تابعنا'

X0, X_END = 360, 600
LOAD_X = X_END - 185           # where he sets the load down (behind him, clear of his kneeling legs)
STEP = 0.029
s_ = SC

CRUSH = dict(STAND, hip=84, torso=56, th1=38, sh1=-34, th2=26, sh2=-40, ua1=36, fa1=56, ua2=28, fa2=48, head=30)
ONE_KNEE = dict(STAND, hip=50, torso=54, th1=82, sh1=-6, th2=14, sh2=-96, ua1=34, fa1=8, ua2=24, fa2=40, head=28)
CARRY = dict(STAND, torso=10, ua1=12, fa1=165, ua2=8, fa2=160, head=-4)
SET_DOWN = dict(STAND, hip=88, torso=38, th1=26, sh1=-22, th2=18, sh2=-24, ua1=20, fa1=40, ua2=14, fa2=34, head=22)
STEPS_X = [lerp(X0 + 40, X_END - 10, j/6) for j in range(7)]
MARKS = [(STEPS_X[1] + 30, 'n'), (STEPS_X[3] + 25, 'n'), (STEPS_X[4] + 30, 'k'), (STEPS_X[5] + 28, 'k')]   # نسينا / أخطأنا

def plan(T):
    return dict(t_knee=0.55, t_outline=T[3] - 0.25, t_shrink0=T[3] + 0.1, t_shrink1=T[5] + 0.55, t_rise=T[5] + 0.6,
                t_walk0=T[6] - 0.1, t_walk1=8.85, t_set=8.95, t_kneel=T[12] + 0.05,
                t_sj=T[38], t_up=T[43] + 0.35)

def load_scale(ta, q): return lerp(2.3, 1.0, ease(seg(ta, q['t_shrink0'], q['t_shrink1'])))

def you(ta, tv, T):
    q = plan(T)
    trem = 1 - seg(ta, q['t_shrink0'], q['t_shrink1'])
    x = X0
    p = dict(CRUSH, torso=CRUSH['torso'] + 3*math.sin(tv*23)*trem, hip=CRUSH['hip'] + 1.5*math.sin(tv*19)*trem)
    p = blend(p, dict(ONE_KNEE, torso=ONE_KNEE['torso'] + 2*math.sin(tv*23)*trem), seg(ta, q['t_knee'], q['t_knee'] + 0.35))
    p = blend(p, dict(CROUCH, torso=30), seg(ta, q['t_rise'], q['t_rise'] + 0.45))
    p = blend(p, CARRY, seg(ta, q['t_rise'] + 0.4, q['t_rise'] + 0.9))
    if ta >= q['t_walk0']:
        u = seg(ta, q['t_walk0'], q['t_walk1'])
        x = lerp(X0, X_END, u)
        p = blend(CARRY, dict(walk((x - X0)*STEP), **{k: CARRY[k] for k in ('torso', 'ua1', 'fa1', 'ua2', 'fa2', 'head')}),
                  seg(ta, q['t_walk0'], q['t_walk0'] + 0.3) * (1 - seg(ta, q['t_walk1'] - 0.3, q['t_walk1'])))
    if ta >= q['t_set']:
        p = blend(CARRY, SET_DOWN, seg(ta, q['t_set'], q['t_set'] + 0.4))
        p = blend(p, STAND, seg(ta, q['t_set'] + 0.45, q['t_kneel']))
    dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
    if ta >= q['t_kneel']:                                         # ربنا — kneels in du'a (through a crouch)
        p = blend(STAND, CROUCH, seg(ta, q['t_kneel'], q['t_kneel'] + 0.5))
        p = blend(p, dua, seg(ta, q['t_kneel'] + 0.45, q['t_kneel'] + 1.2))
        look = -18*window(ta, T[21], T[29] + 0.6, 0.6)            # looks up at the chains
        p = dict(p, head=p['head'] + look)
    if ta >= q['t_sj']:                                            # واعف عنا — from kneeling into sujood
        p = blend(dua, KNEEL_UP, seg(ta, q['t_sj'], q['t_sj'] + 0.7))
        p = blend(p, SUJOOD, seg(ta, q['t_sj'] + 0.6, q['t_sj'] + 1.8))
    if ta >= q['t_up']:                                            # أنت مولانا — rises straight into du'a
        p = from_sujood(ta, q['t_up'], 1.8)
        osc = seg(ta, q['t_up'] + 1.0, q['t_up'] + 1.6)
        p = dict(p, fa1=p['fa1'] + 3*math.sin(tv*1.6)*osc, fa2=p['fa2'] + 3*math.sin(tv*1.6)*osc,
                 head=p.get('head', 0) - 16*seg(ta, T[45], T[45] + 1.0))      # looks up towards the dawn
    return x, p

# ---------- props ----------
def pack_path(cx, cy, k, ang, seed=4):
    rnd = random.Random(seed); pth = skia.Path()
    R = 62*s_*k; n = 14; ca, sa = math.cos(ang), math.sin(ang)
    for j in range(n):
        th = j/n*2*math.pi; rr = R*(0.9 + 0.12*rnd.random())
        px, py = math.cos(th)*rr*0.95, math.sin(th)*rr*1.2
        (pth.moveTo if j == 0 else pth.lineTo)(cx + px*ca - py*sa, cy + px*sa + py*ca)
    pth.close(); return pth

def pack_pose(J, k, face=1):
    hip, sh = J['hip'], J['sh']
    dx, dy = sh[0] - hip[0], sh[1] - hip[1]; L = math.hypot(dx, dy) or 1; tx, ty = dx/L, dy/L
    nx, ny = ty*face, -tx*face; R = 62*J['s']*k
    return (hip[0] + tx*L*0.62 + nx*(R*0.95 + 6) + tx*R*0.25, hip[1] + ty*L*0.62 + ny*(R*0.95 + 6) + ty*R*0.25,
            math.atan2(ty, tx) + math.pi/2)

def draw_pack(cv, cx, cy, k, ang, a=1.0, shade=1.0):
    if a <= 0.01: return
    lp = pack_path(cx, cy, k, ang)
    cv.drawPath(pack_path(cx + 6, cy + 8, k, ang), fill((8, 10, 16), 0.55*a))
    cv.drawPath(lp, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(cx, cy - 80*k), (cx, cy + 80*k)], [C((62, 66, 80), a), C((34, 37, 48), a)])))
    cv.drawPath(lp, stroke((96, 102, 120), 0.95*a, 3))
    rnd = random.Random(8); ca, sa = math.cos(ang), math.sin(ang)
    for _ in range(int(4 + 3*k)):
        ox, oy = rnd.uniform(-0.5, 0.5)*62*s_*k, rnd.uniform(-0.6, 0.6)*62*s_*k
        px, py = cx + ox*ca - oy*sa, cy + ox*sa + oy*ca
        cv.drawLine(px, py, px + rnd.uniform(-14, 14)*k, py + rnd.uniform(8, 20)*k, stroke((26, 28, 38), 0.8*a*shade, 2.5))

def chain(cv, x, y_top, y_end, a, tv, ph=0.0):
    """A hanging chain with a heavy iron weight at the end (إصر)."""
    if a <= 0.01: return
    sway = 6*math.sin(tv*1.3 + ph)
    n = max(2, int((y_end - y_top)/22))
    for j in range(n):
        yy = y_top + j*22; xx = x + sway*(j/n)
        r = skia.Rect(xx - 7, yy, xx + 7, yy + 24) if j % 2 == 0 else skia.Rect(xx - 3, yy, xx + 3, yy + 24)
        cv.drawRRect(skia.RRect.MakeRectXY(r, 7, 7), stroke((120, 126, 142), 0.9*a, 4))
    wx, wy = x + sway, y_end + 10
    body = skia.Path(); body.moveTo(wx - 30, wy + 62); body.lineTo(wx - 20, wy + 8); body.lineTo(wx + 20, wy + 8); body.lineTo(wx + 30, wy + 62); body.close()
    cv.drawPath(body, fill((44, 46, 56), a)); cv.drawPath(body, stroke((110, 116, 132), 0.9*a, 3))
    cv.drawCircle(wx, wy + 4, 9, stroke((120, 126, 142), 0.9*a, 4))

def dawn(cv, a):
    if a <= 0.01: return
    cx, cy = W*0.78, FLOOR + 10
    for r, al in ((900, 0.32), (520, 0.38), (260, 0.5)):
        cv.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (cx, cy), r, [C((236, 214, 170), al*a), C((140, 200, 190), 0.6*al*a), C((140, 200, 190), 0)], [0, 0.45, 1])))
    sun = skia.Path(); sun.addCircle(cx, cy + 60 - 70*a, 70)
    cv.save(); cv.clipRect(skia.Rect(0, 0, W, FLOOR)); cv.drawPath(sun, fill((250, 238, 210), 0.85*a)); cv.restore()

# ---------- camera ----------
def cam_keys(T, q, xs):
    return [(-0.3, 1.75, X0 - 40, FLOOR - 230), (0.35, 1.75, X0 - 40, FLOOR - 230), (2.0, 1.0, W/2, FLOOR - 300),
            (q['t_rise'] - 0.1, 1.0, W/2, FLOOR - 300), (q['t_rise'] + 1.3, 1.4, xs(q['t_rise'] + 1.3) - 30, FLOOR - 240),
            (q['t_walk1'], 1.4, X_END - 30, FLOOR - 240), (q['t_kneel'] + 1.0, 1.3, X_END - 60, FLOOR - 250),
            (T[19] + 0.3, 1.3, X_END - 60, FLOOR - 250), (T[21] + 1.0, 1.0, W/2, FLOOR - 330),
            (T[30] + 0.5, 1.0, W/2, FLOOR - 330), (T[32], 1.12, X_END - 110, FLOOR - 300),
            (q['t_sj'] + 0.3, 1.12, X_END - 110, FLOOR - 300), (q['t_sj'] + 1.8, 1.35, X_END + 20, FLOOR - 210),
            (q['t_up'], 1.35, X_END + 20, FLOOR - 210), (T[45] + 0.3, 1.0, W/2, FLOOR - 300), (999, 1.0, W/2, FLOOR - 300)]

def _cam(cv, ta, T, q):
    keys = cam_keys(T, q, lambda t: you(t, t, T)[0])
    z, cx, cy = 1.0, W/2, FLOOR - 300
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= ta < t1:
            u = ease(seg(ta, t0, t1)); z, cx, cy = lerp(z0, z1, u), lerp(x0, x1, u), lerp(y0, y1, u)
            if q['t_rise'] + 1.3 <= ta < q['t_walk1']:              # follow him while he walks
                cx = you(ta, ta, T)[0] - 30
            break
    cv.translate(W/2, FLOOR - 300); cv.scale(z, z); cv.translate(-cx, -cy)

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    sky(cv)
    da = seg(ta, T[45] - 0.3, T[48])
    stars(cv, tv, a=(0.5 + 0.5*seg(ta, q['t_rise'], q['t_rise'] + 2))*(1 - 0.7*da))
    dawn(cv, da)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    x, p = you(ta, tv, T)
    cv.save(); _cam(cv, ta, T, q)
    floor_line(cv, -300, W + 300)
    # the ones before us — far away on a distant ridge, bent under chains and loads
    pb = window(ta, T[26] - 0.4, T[30] + 0.8, 0.7)
    if pb > 0:
        cv.drawLine(-200, FLOOR - 170, W + 200, FLOOR - 170, stroke((60, 66, 82), 0.5*pb, 2))
        for j, bx in enumerate((80, 190, 300, 860, 980)):
            bxx = bx + (ta - T[26])*14
            pj = dict(walk((ta - T[26])*2.4 + j), torso=42, head=30, ua1=30, fa1=50, ua2=20, fa2=40)
            Jb = fig_joints(bxx, pj, 1, s=0.55, y=-170)
            pcx, pcy, pang = pack_pose(Jb, 0.42/0.55*0.55)
            draw_pack(cv, pcx, pcy, 0.42, pang, a=0.5*pb)
            figure(cv, bxx, pj, 1, P['heed'], 0.5*pb, s=0.55, y=-170, width=10, glow_r=3, heart='hollow')
    ks = load_scale(ta, q)
    fits = seg(ta, q['t_shrink1'] - 0.15, q['t_shrink1'] + 0.25)
    lb = window(ta, q['t_shrink0'] - 0.3, q['t_shrink1'] + 0.6, 0.4)
    light_beam(cv, X0 - 30, 0.6*lb, w=320)
    # du'a light; مغفرة: a soft light settles over him; أنت مولانا: a beam
    dua_a = seg(ta, q['t_kneel'] + 0.5, q['t_kneel'] + 2.0)
    cover = seg(ta, T[40], T[41] + 0.5)
    light_beam(cv, X_END + 40, 0.75*seg(ta, T[44], T[44] + 1.2), w=240)
    aura(cv, x - 260, x + 260, 0.35*seg(ta, q['t_walk0'], q['t_walk0'] + 1) + 0.25*dua_a + 0.35*cover)
    if cover > 0:
        cv.drawCircle(X_END + 30, FLOOR - 60, 230, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (X_END + 30, FLOOR - 60), 230, [C(P['teal'], 0.35*cover), C(P['teal'], 0.12*cover), C(P['teal'], 0)], [0, 0.6, 1])))
    rising_light(cv, tv, x - 200, x + 200, amount=0.4*dua_a + 0.6*seg(ta, T[45], T[47]))
    # ارحمنا — gentle light falling like rain
    ra = window(ta, T[42] - 0.1, T[44] + 1.5, 0.6)
    if ra > 0:
        rnd = random.Random(3)
        for j in range(46):
            u0, sp = rnd.random(), rnd.uniform(0.35, 0.6)
            yy = 760 + ((tv*sp*300 + u0*700) % 700)
            xx = X_END - 320 + rnd.random()*640
            pr = fill((225, 250, 242), 0.75*ra*math.sin(min(1, (yy - 760)/700)*math.pi))
            pr.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2)); cv.drawCircle(xx, yy, 3, pr)
    # the load (on his back, then set down behind him)
    J = fig_joints(x, p, 1)
    if ta < q['t_set'] + 0.15:
        cx, cy, ang = pack_pose(J, ks)
    else:
        u = ease(seg(ta, q['t_set'] + 0.1, q['t_set'] + 0.5))
        c0x, c0y, a0 = pack_pose(fig_joints(X_END, SET_DOWN, 1), 1.0)
        cx, cy, ang = lerp(c0x, LOAD_X, u), lerp(c0y, FLOOR - 62*s_*1.15, u), lerp(a0, 0.0, u)
    draw_pack(cv, cx, cy, ks, ang, shade=lerp(1.0, 0.75, fits))
    if lb > 0: cv.drawPath(pack_path(cx, cy, ks, ang), glow_stroke(P['teal'], 0.35*lb, 6, 8))
    if ta < q['t_set'] + 0.15:
        sh, hip = J['sh'], J['hip']
        cv.drawLine(sh[0] + 6, sh[1] + 4, cx + math.cos(ang - 1.1)*40*ks, cy + math.sin(ang - 1.1)*40*ks, stroke((120, 110, 96), 0.95, 5))
        cv.drawLine(hip[0] + 8, hip[1] - 10, cx + math.cos(ang + 1.3)*44*ks, cy + math.sin(ang + 1.3)*44*ks, stroke((120, 110, 96), 0.95, 5))
    # ولا تحملنا ما لا طاقة لنا به — the ghost of the huge load looms behind him, then dissolves
    ga = window(ta, T[31] - 0.3, T[36] + 0.6, 0.8)
    if ga > 0:
        diss = seg(ta, T[35], T[37] + 0.4)
        gx = lerp(150, LOAD_X - 20, ease(seg(ta, T[31] - 0.3, T[34])))
        draw_pack(cv, gx, FLOOR - 230, 2.3, -0.15, a=0.55*ga*(1 - diss))
        if diss > 0:
            rnd = random.Random(6)
            for j in range(40):
                ox, oy = rnd.uniform(-150, 150), rnd.uniform(-170, 170)
                cv.drawCircle(gx + ox, FLOOR - 230 + oy - 120*diss, 3, fill((150, 156, 172), 0.7*math.sin(diss*math.pi)))
    # the path: lit steps, and the dark marks of forgetting / mistakes, later turned to light (عفو)
    hx, hy = J['heart']
    for j, sx in enumerate(STEPS_X):
        if ta >= q['t_walk0'] and (x >= sx or ta > q['t_walk1']):
            t_pass = lerp(q['t_walk0'], q['t_walk1'], (sx - X0)/(X_END - X0))
            a = seg(ta, t_pass, t_pass + 0.3)
            cv.drawOval(skia.Rect(sx - 26, FLOOR - 5, sx + 26, FLOOR + 7), glow(P['teal'], 0.8*a, 10))
            cv.drawOval(skia.Rect(sx - 16, FLOOR - 3, sx + 16, FLOOR + 4), fill((225, 250, 242), 0.95*a))
            u = seg(ta, t_pass + 0.1, t_pass + 1.1)
            if 0 < u < 1:
                light_orb(cv, lerp(sx, hx, ease(u)), lerp(FLOOR - 10, hy, ease(u)) - 30*math.sin(u*math.pi), a=math.sin(u*math.pi)**0.6, r=8, tv=tv)
    for j, (mx, kind) in enumerate(MARKS):
        t_on = (T[16] if kind == 'n' else T[18]) + 0.35*(j % 2)
        t_af = T[38] + 0.3 + 0.35*j
        on, af = seg(ta, t_on, t_on + 0.4), seg(ta, t_af, t_af + 0.8)
        if on > 0 and af < 1:
            cv.drawOval(skia.Rect(mx - 30, FLOOR - 8, mx + 30, FLOOR + 10), fill((70, 30, 36), 0.95*on*(1 - af)))
            cv.drawOval(skia.Rect(mx - 18, FLOOR - 4, mx + 18, FLOOR + 6), fill((24, 12, 16), 0.95*on*(1 - af)))
            cv.drawOval(skia.Rect(mx - 30, FLOOR - 8, mx + 30, FLOOR + 10), stroke((120, 60, 66), 0.6*on*(1 - af), 2))
        if af > 0:
            cv.drawOval(skia.Rect(mx - 24, FLOOR - 5, mx + 24, FLOOR + 7), glow(P['teal'], 0.8*af, 10))
            cv.drawOval(skia.Rect(mx - 15, FLOOR - 3, mx + 15, FLOOR + 4), fill((225, 250, 242), 0.95*af))
            if af < 1:
                for m in range(6):
                    cv.drawCircle(mx - 15 + m*6, FLOOR - 10 - 60*af - 8*(m % 2), 2.5, fill(P['teal'], 0.9*(1 - af)))
    # إصرا — chains with heavy weights lower towards him and stop above his du'a; then rise away
    ca = window(ta, T[21] - 0.2, T[30] + 0.4, 0.5)
    if ca > 0:
        down = ease(seg(ta, T[21] - 0.2, T[23] + 0.3)); up = ease(seg(ta, T[29], T[30] + 0.5))
        for j, (cxx, ph) in enumerate(((X_END - 90, 0.0), (X_END + 60, 1.7), (X_END + 190, 3.1))):
            yb = lerp(780, 935 + 15*(j % 2), down) - 200*up
            chain(cv, cxx, 720, max(yb, 760), ca*(1 - up), tv, ph)
        if down > 0.95 and up < 1:                                 # held back above him by the light of his du'a
            arc_ = skia.Path(); arc_.addArc(skia.Rect(X_END - 230, 1000, X_END + 330, 1440), 200, 140)
            cv.drawPath(arc_, glow_stroke(P['teal'], 0.55*(1 - up)*ca, 8, 10))
    # pebbles/dust when he buckles; the dashed outline of what he can carry
    if ta < 1.3:
        rnd = random.Random(2)
        for j in range(10):
            u = seg(ta, q['t_knee'] + j*0.02, q['t_knee'] + 0.7 + j*0.02)
            if 0 < u < 1:
                ang2 = rnd.uniform(0.3, 2.8)
                cv.drawCircle(X0 + 40 + math.cos(ang2)*90*u, FLOOR - math.sin(ang2)*60*u + 80*u*u, 2.5, fill(DUST, 0.8*(1 - u)))
    oa = seg(ta, q['t_outline'], q['t_outline'] + 0.5) * (1 - fits)
    if oa > 0 or 0 < fits < 1:
        ocx, ocy, oang = pack_pose(J, 1.0)
        op = pack_path(ocx, ocy, 1.0, oang)
        dash = stroke(P['teal'], max(oa, 0.9*math.sin(fits*math.pi)), 3.5)
        dash.setPathEffect(skia.DashPathEffect.Make([16, 10], tv*30))
        cv.drawPath(op, glow_stroke(P['teal'], 0.6*max(oa, math.sin(fits*math.pi)), 8, 8))
        cv.drawPath(op, dash)
        if 0 < fits < 1:
            cv.drawCircle(ocx, ocy, 62*s_*(1 + 0.6*fits), stroke((225, 250, 242), 0.8*(1 - fits), 3))
    heart_a = (0.12 + 0.3*seg(ta, q['t_shrink1'], q['t_rise'] + 0.6) + 0.3*seg(ta, q['t_walk0'], q['t_walk1'])
               + 0.15*dua_a + 0.25*cover)
    figure(cv, x, p, 1, P['main'], heart='light', heart_a=min(1, heart_a), width=12, glow_r=12)
    cv.restore()
