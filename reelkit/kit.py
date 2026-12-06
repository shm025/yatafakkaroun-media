"""Animation kit for لعلّهم يتفكّرون reels.

Everything draws onto a skia canvas in a 1080x1920 frame. Time helpers take seconds.
Figures are glowing stick people; colors come from PALETTE. See SCENE_GUIDE.md for usage.
"""
import math, random
import skia

W, H, FPS = 1080, 1920, 30
FLOOR = 1400

PALETTE = dict(
    bg_top=(9, 14, 26), bg_bot=(16, 25, 40), night=(22, 32, 52),
    teal=(143, 211, 193),        # remembrance / guidance / iman
    main=(244, 247, 246),        # "you" — the viewer
    group=(196, 207, 210),       # believers / people
    heed=(122, 132, 145),        # the heedless
    gold=(233, 196, 106), gold_d=(176, 132, 52),   # dunya: wealth, adornment
    cash=(150, 200, 150), cash_d=(70, 110, 80),
    desire=(240, 160, 110),      # hawa: flickering desire light
    danger=(196, 92, 84),        # fire / punishment — use sparingly, desaturated
    text=(238, 242, 240),
)
P = PALETTE

# ---------------- helpers ----------------
def C(rgb, a=1.0): return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(max(0, min(1, a))*255))
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(u): u = clamp(u); return u*u*(3-2*u)
def seg(t, a, b):
    """0→1 eased as t goes a→b."""
    return ease((t-a)/(b-a)) if b > a else float(t >= a)
def window(t, a, b, fade=0.4):
    """1 inside [a,b] with fades at both ends."""
    return seg(t, a, a+fade) * (1 - seg(t, b-fade, b))
def lerp(a, b, u): return a + (b-a)*u
def glow(col, a, r):
    p = skia.Paint(AntiAlias=True, Color=C(col, a)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)); return p
def glow_stroke(col, a, w, r):
    """Blurred glow along a line/open path (glow() fills — never use it on an open path, it fills the shape)."""
    p = stroke(col, a, w); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)); return p
def fill(col, a=1.0): return skia.Paint(AntiAlias=True, Color=C(col, a))
def stroke(col, a, w): return skia.Paint(AntiAlias=True, Color=C(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                                         StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)

# ---------------- figure rig ----------------
L_T, L_TH, L_SH, L_UA, L_FA, HR = 80, 50, 50, 40, 38, 20
SC = 1.35        # default figure scale (≈300 px tall standing)

# angles: degrees from straight down; positive = toward the direction the figure faces
STAND      = dict(hip=100, torso=0,  th1=0,  sh1=0,   th2=0,  sh2=0,   ua1=8,   fa1=5,   ua2=-8,  fa2=-3, head=0)
KNEEL_DUA  = dict(hip=22,  torso=6,  th1=71, sh1=-90, th2=71, sh2=-90, ua1=32,  fa1=150, ua2=28,  fa2=145, head=0)
KNEEL_REST = dict(hip=22,  torso=4,  th1=71, sh1=-90, th2=71, sh2=-90, ua1=18,  fa1=72,  ua2=14,  fa2=68, head=0)
HALF       = dict(hip=62,  torso=24, th1=62, sh1=-25, th2=40, sh2=-60, ua1=40,  fa1=70,  ua2=-10, fa2=0, head=0)
SUJOOD     = dict(hip=64,  torso=104, th1=6,  sh1=-90, th2=2,  sh2=-90, ua1=-62, fa1=52, ua2=-57, fa2=50, head=16, arm_w=0.75)   # palms by the head, elbows raised back
SIT        = dict(hip=14,  torso=-4, th1=88, sh1=20,  th2=80, sh2=10,  ua1=20,  fa1=60,  ua2=10,  fa2=55, head=0)
HANDS_UP   = dict(hip=100, torso=-3, th1=0,  sh1=0,   th2=0,  sh2=0,   ua1=118, fa1=150, ua2=104, fa2=138, head=-14)
REACH      = dict(hip=98,  torso=18, th1=12, sh1=0,   th2=-14, sh2=-8, ua1=95,  fa1=100, ua2=60,  fa2=80, head=0)
SLUMP      = dict(hip=96,  torso=14, th1=4,  sh1=0,   th2=-4, sh2=0,   ua1=-4,  fa1=-2,  ua2=-10, fa2=-6, head=35)
KNEEL_UP   = dict(hip=60,  torso=4,  th1=4,  sh1=-90, th2=4,  sh2=-90, ua1=16,  fa1=24,  ua2=10,  fa2=16, head=0)
CROUCH     = dict(hip=58,  torso=28, th1=78, sh1=-12, th2=70, sh2=-20, ua1=40,  fa1=55,  ua2=34,  fa2=50, head=0)
RUKU       = dict(hip=100, torso=88, th1=0,  sh1=0,   th2=0,  sh2=0,   ua1=22,  fa1=10,  ua2=18,  fa2=8,  head=-14)
KNEEL_SAD  = dict(hip=22,  torso=28, th1=71, sh1=-90, th2=71, sh2=-90, ua1=10,  fa1=20,  ua2=4,   fa2=12, head=40)

POSE_DEFAULTS = dict(head=0, arm_w=1.0, head_front=0)
def blend(p, q, u): return {k: lerp(p.get(k, POSE_DEFAULTS.get(k, 0)), q.get(k, POSE_DEFAULTS.get(k, 0)), u) for k in set(p) | set(q)}

def walk(ph, speed=1.0):
    """Walk cycle pose; ph = phase in radians (use tv*5.2)."""
    s = math.sin(ph)
    return dict(hip=98+2*math.cos(2*ph), torso=5, th1=24*s, sh1=24*s - 28*max(0, math.sin(ph+1.6)),
                th2=-24*s, sh2=-24*s - 28*max(0, math.sin(ph+1.6+math.pi)),
                ua1=-20*s, fa1=-20*s+18, ua2=20*s, fa2=20*s+18, head=0)

def beckon(tv):
    return dict(STAND, ua1=125, fa1=150 + 28*math.sin(tv*7))

def fig_joints(x, pose, face=1, s=SC, y=0.0, tilt=0.0):
    """Forward kinematics. face=±1 (fractional values squash the figure → 3-D turn). y lifts/drops the figure,
    tilt rotates the whole figure around its hip (degrees, + = falls forward)."""
    if abs(face) < 0.08: face = 0.08 if face >= 0 else -0.08
    def d(a): r = math.radians(a); return (math.sin(r)*face, math.cos(r))
    def add(p, L, a): v = d(a); return (p[0]+v[0]*L*s, p[1]+v[1]*L*s)
    t = tilt
    hip = (x, FLOOR - pose['hip']*s + y)
    sh = add(hip, L_T, 180-pose['torso']-t)
    head = add(sh, HR+6, 180-pose['torso']*1.2-pose.get('head', 0)-t)
    k1 = add(hip, L_TH, pose['th1']+t); f1 = add(k1, L_SH, pose['sh1']+t)
    k2 = add(hip, L_TH, pose['th2']+t); f2 = add(k2, L_SH, pose['sh2']+t)
    e1 = add(sh, L_UA, pose['ua1']+t); h1 = add(e1, L_FA, pose['fa1']+t)
    e2 = add(sh, L_UA, pose['ua2']+t); h2 = add(e2, L_FA, pose['fa2']+t)
    heart = (lerp(hip[0], sh[0], .72) + 4*face*s, lerp(hip[1], sh[1], .72))
    return dict(hip=hip, sh=sh, head=head, hands=(h1, h2), heart=heart, s=s, head_front=pose.get('head_front', 0) > 0.5, arm_w=pose.get('arm_w', 1.0),
                segs=[(hip, sh), (hip, k2), (k2, f2), (sh, e2), (e2, h2), (hip, k1), (k1, f1), (sh, e1), (e1, h1)])

def draw_fig(cv, J, col, a=1.0, glow_r=10, heart=None, heart_a=1.0, width=11, blindfold=None):
    """heart: 'light' (teal glowing), 'hollow' (dark empty), or None. blindfold: color or None.
    Far-side limbs (one leg, one arm) are drawn slightly dimmer for depth."""
    if a <= 0.01: return
    s = J['s']; segs = J['segs']
    def path_of(ss):
        p = skia.Path()
        for (p0, p1) in ss: p.moveTo(*p0); p.lineTo(*p1)
        return p
    # glow pass (whole figure)
    g = stroke(col, a*0.45, width*s*1.8); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, glow_r))
    cv.drawPath(path_of(segs), g)
    gf = fill(col, a*0.45); gf.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, glow_r))
    cv.drawCircle(J['head'][0], J['head'][1], HR*s*1.15, gf)
    far = [c*0.72 for c in col]
    aw = J.get('arm_w', 1.0)
    cv.drawPath(path_of(segs[1:3]), stroke(far, a, width*s))                 # far leg
    cv.drawPath(path_of(segs[3:5]), stroke(far, a, width*s*aw))              # far arm
    cv.drawPath(path_of(segs[0:1] + segs[5:7]), stroke(col, a, width*s))     # torso + near leg
    if not J.get('head_front'): cv.drawCircle(J['head'][0], J['head'][1], HR*s, fill(col, a))
    cv.drawPath(path_of(segs[7:9]), stroke(col, a, width*s*aw))             # near arm
    if J.get('head_front'):                                                  # e.g. sujood: head in front of the arms
        cv.drawCircle(J['head'][0], J['head'][1], HR*s + 3*s, fill(P['bg_bot'], a*0.4))
        cv.drawCircle(J['head'][0], J['head'][1], HR*s, fill(col, a))
    if blindfold:
        hx, hy = J['head']
        cv.drawRect(skia.Rect(hx-HR*s*1.05, hy-HR*s*0.32, hx+HR*s*1.05, hy+HR*s*0.12), fill(blindfold, a))
    hx, hy = J['heart']
    if heart == 'light':
        cv.drawCircle(hx, hy, (7+5*heart_a)*s, glow(P['teal'], a*heart_a*0.8, 9*heart_a+3))
        cv.drawCircle(hx, hy, 5*s, fill((235, 250, 245), a*heart_a))
    elif heart == 'hollow':
        cv.drawCircle(hx, hy, 7*s, fill((20, 26, 36), a))
        cv.drawCircle(hx, hy, 7*s, stroke((70, 78, 90), a, 2))

def figure(cv, x, pose, face=1, col=None, a=1.0, s=SC, y=0.0, tilt=0.0, heart=None, heart_a=1.0, blindfold=None, width=11, glow_r=10):
    """One-call convenience: pose → joints → draw. Returns joints."""
    J = fig_joints(x, pose, face, s, y, tilt)
    draw_fig(cv, J, col or P['main'], a, glow_r, heart, heart_a, width, blindfold)
    return J

def dissolve(cv, J, q, col=None, seed=3):
    """Break a figure into drifting particles; q: 0 (whole) → 1 (gone)."""
    rnd = random.Random(seed); col = col or P['heed']
    for (p0, p1) in J['segs'] + [(J['head'], J['head'])]:
        for k in range(9):
            u = k/8; px = lerp(p0[0], p1[0], u); py = lerp(p0[1], p1[1], u)
            vx, vy = rnd.uniform(-50, 90), rnd.uniform(-160, 10)
            a = 0.9*(1 - q)**1.4
            cv.drawCircle(px + vx*q*1.6, py + vy*q*1.6 + 60*q*q, 5.5*(1-q*0.7), fill(col, a))

def to_sujood(t, t0, dur=2.0, start=None):
    """Slow, clean descent into sujood: standing → crouch (knees forward) → knees down → forehead to the floor."""
    p = start or STAND
    p = blend(p, CROUCH, seg(t, t0, t0 + dur*0.4))
    p = blend(p, KNEEL_UP, seg(t, t0 + dur*0.35, t0 + dur*0.65))
    return blend(p, SUJOOD, seg(t, t0 + dur*0.6, t0 + dur))

def from_sujood(t, t0, dur=1.8, end=None):
    """Rise from sujood to sitting up in du'a; if `end` is a standing pose, continue up through a crouch."""
    p = blend(SUJOOD, KNEEL_DUA, seg(t, t0, t0 + dur*0.5))
    if not end: return p
    p = blend(p, CROUCH, seg(t, t0 + dur*0.5, t0 + dur*0.75))
    return blend(p, end, seg(t, t0 + dur*0.72, t0 + dur))

def sujood_motion(t, t_down, t_up, down=1.8, up=1.6, start=None, end=None):
    """APPROVED sujood (Salim, Nov 2026) — use this for any prostration.
    start pose (default STAND) → slow descent (crouch → upright kneel → sujood) from t_down → hold →
    from t_up rise straight into kneeling du'a with hands raised (end=None), or on to `end` (e.g. STAND).
    Keep the hold ≥ 1.5 s: t_up - (t_down + down) >= 1.5."""
    start = start or STAND
    if t < t_down: return start
    if t < t_up: return to_sujood(t, t_down, down, start)
    return from_sujood(t, t_up, up, end)

def walk_x(t, t0, t1, x0, x1):
    """Position for a walk from x0 (at t0) to x1 (at t1); clamps outside."""
    return lerp(x0, x1, clamp((t-t0)/(t1-t0)))

# ---------------- environment ----------------
_rnd = random.Random(7)
STARS = [(_rnd.uniform(0, 1), _rnd.uniform(0, 1), _rnd.uniform(0, 6.28)) for _ in range(70)]

def sky(cv, horizon=None):
    hz = horizon or P['night']
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, FLOOR)], [C(P['bg_top']), C(P['bg_bot']), C(hz)], [0, .55, 1])))
    cv.drawRect(skia.Rect(0, FLOOR, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR), (0, H)], [C(hz), C((6, 9, 16))])))

def stars(cv, tv, a=1.0):
    for (u, v, ph) in STARS[:40]:
        cv.drawCircle(u*W, 120 + v*1040, 1.4, fill((220, 230, 240), a*0.6*(0.25 + 0.2*math.sin(tv*1.3 + ph))))

def floor_line(cv, x0=0, x1=W):
    cv.drawLine(x0, FLOOR+1, x1, FLOOR+1, skia.Paint(AntiAlias=True, StrokeWidth=2, Shader=skia.GradientShader.MakeLinear(
        [(x0, 0), (x1, 0)], [C(P['teal'], 0), C(P['teal'], .35), C(P['teal'], 0)])))

def day_cycle_horizon(u):
    """u 0→1: dawn → day → dusk → night horizon colour (for 'morning and evening')."""
    dawn, day, dusk, night = (70, 52, 60), (38, 58, 78), (62, 46, 84), P['night']
    if u < .33: return [lerp(a, b, u/.33) for a, b in zip(dawn, day)]
    if u < .75: return [lerp(a, b, (u-.33)/.42) for a, b in zip(day, dusk)]
    return [lerp(a, b, clamp((u-.75)/.25)) for a, b in zip(dusk, night)]

def sun(cv, u, a=1.0):
    """Sun on an arc, u 0 (rise, left) → 1 (set, right)."""
    sx = lerp(110, 970, u); sy = 1360 - math.sin(u*math.pi)*330
    cv.drawCircle(sx, sy, 70, glow((255, 226, 190), 0.35*a, 40))
    cv.drawCircle(sx, sy, 34, fill((255, 240, 220), 0.85*a))

def moon(cv, x=150, y=1080, a=1.0, horizon=None):
    cv.drawCircle(x, y, 28, fill((225, 232, 238), 0.55*a))
    cv.drawCircle(x+13, y-8, 26, fill(horizon or P['night'], a))

# ---------------- light / guidance ----------------
def rising_light(cv, tv, x0, x1, amount=1.0, base_y=1290, col=None):
    """Teal particles rising from a group (du'a, dhikr, sincerity)."""
    col = col or P['teal']
    for i, (u, v, ph) in enumerate(STARS):
        life = ((tv*0.22 + u) % 1.0)
        px = lerp(x0, x1, (i*0.618) % 1) + 14*math.sin(tv + ph)
        py = base_y - life*560
        p = fill(col, math.sin(life*math.pi)*(0.25 + 0.9*amount)*0.55)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3))
        cv.drawCircle(px, py, 2.2 + 0.75*((i*7) % 3), p)

def aura(cv, x0, x1, amount=1.0, col=None, y0=1080, y1=1460):
    cv.drawOval(skia.Rect(x0, y0, x1, y1), glow(col or P['teal'], 0.18*amount, 90))

def light_orb(cv, x, y, a=1.0, r=16, col=None, tv=0):
    """A calm guiding light (هدى / نور)."""
    col = col or P['teal']; pr = 1 + 0.08*math.sin(tv*2)
    cv.drawCircle(x, y, r*3*pr, glow(col, 0.35*a, r*2))
    cv.drawCircle(x, y, r*pr, fill((235, 250, 245), 0.95*a))

def light_beam(cv, x, a=1.0, w=180, col=None):
    """Soft vertical beam from the sky onto the floor at x (mercy, guidance)."""
    col = col or P['teal']
    pth = skia.Path(); pth.moveTo(x-w*0.25, 0); pth.lineTo(x+w*0.25, 0); pth.lineTo(x+w/2, FLOOR); pth.lineTo(x-w/2, FLOOR); pth.close()
    cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (0, FLOOR)], [C(col, 0), C(col, 0.22*a)])))
    cv.drawOval(skia.Rect(x-w*0.6, FLOOR-14, x+w*0.6, FLOOR+14), glow(col, 0.5*a, 20))

def light_gate(cv, x, a=1.0, w=150, h=330, col=None, tv=0):
    """An arched doorway of light standing on the floor (Jannah, repentance, a way out)."""
    col = col or P['teal']
    r = skia.RRect.MakeRectXY(skia.Rect(x-w/2, FLOOR-h, x+w/2, FLOOR), w/2, w/2)
    cv.drawRRect(r, glow(col, 0.45*a*(0.9+0.1*math.sin(tv*2)), 40))
    cv.drawRRect(r, fill((225, 245, 238), 0.85*a))
    cv.drawRRect(r, stroke(col, a, 4))

def path_light(cv, x0, x1, a=1.0, col=None):
    """Glowing straight path along the floor (الصراط المستقيم)."""
    col = col or P['teal']
    cv.drawRect(skia.Rect(x0, FLOOR-3, x1, FLOOR+6), glow(col, 0.6*a, 10))
    cv.drawLine(x0, FLOOR+1, x1, FLOOR+1, stroke((230, 250, 245), 0.9*a, 3))

def cliff(cv, edge_x, side=1, a=1.0):
    """Floor ends at edge_x (side=1: abyss to the right). Draw before figures."""
    x0, x1 = (edge_x, W) if side > 0 else (0, edge_x)
    cv.drawRect(skia.Rect(x0, FLOOR-2, x1, H), fill((4, 6, 10), a))
    cv.drawRect(skia.Rect(x0, FLOOR, x1, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR), (0, H)], [C((2, 3, 6), a), C((0, 0, 0), a)])))
    cv.drawLine(edge_x, FLOOR, edge_x, FLOOR+80, stroke(P['group'], 0.25*a, 2))

def rain(cv, tv, a=1.0, x0=0, x1=W, col=(170, 190, 210), n=90):
    for i in range(n):
        u = (i*0.6180339) % 1
        y = ((tv*900 + i*137) % (FLOOR+200)) - 200
        x = lerp(x0, x1, u)
        cv.drawLine(x, y, x-6, y+30, stroke(col, 0.35*a, 2))

def dark_cloud(cv, x, y, a=1.0, w=360, tv=0):
    for i, (dx, dy, r) in enumerate([(-0.3, 0, .22), (0, -0.12, .28), (0.3, 0, .22), (0.12, 0.08, .2), (-0.12, 0.08, .2)]):
        cv.drawCircle(x+dx*w + 6*math.sin(tv*0.7+i), y+dy*w, r*w, glow((40, 46, 58), 0.9*a, 18))

# ---------------- dunya (worldly adornment) ----------------
def gold_bar(cv, x, y, w, a):
    h = w*0.32; t = w*0.16
    p = skia.Path(); p.moveTo(x-w/2, y); p.lineTo(x+w/2, y); p.lineTo(x+w/2-t, y-h); p.lineTo(x-w/2+t, y-h); p.close()
    cv.drawPath(p, glow(P['gold'], .35*a, 12)); cv.drawPath(p, fill(P['gold'], .95*a))
    top = skia.Path(); top.moveTo(x-w/2+t, y-h); top.lineTo(x+w/2-t, y-h); top.lineTo(x+w/2-t*1.6, y-h*1.25); top.lineTo(x-w/2+t*1.6, y-h*1.25); top.close()
    cv.drawPath(top, fill((250, 222, 150), .95*a)); cv.drawPath(p, stroke(P['gold_d'], .9*a, 1.5))

_DOLLAR = skia.Font(skia.Typeface('DejaVu Sans'), 16)
def banknote(cv, x, y, ang, a, w=96):
    h = w*0.46
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    r = skia.Rect(-w/2, -h/2, w/2, h/2)
    cv.drawRoundRect(r, 4, 4, glow(P['cash'], .3*a, 10)); cv.drawRoundRect(r, 4, 4, fill(P['cash'], .92*a))
    cv.drawRoundRect(skia.Rect(-w/2+5, -h/2+5, w/2-5, h/2-5), 3, 3, stroke(P['cash_d'], .8*a, 1.6))
    cv.drawCircle(0, 0, h*0.27, stroke(P['cash_d'], .85*a, 2))
    _DOLLAR.setSize(h*0.36); _DOLLAR.setEmbolden(True)
    cv.drawSimpleText('$', -h*0.1, h*0.13, _DOLLAR, fill(P['cash_d'], .9*a))
    cv.restore()

def coin(cv, x, y, r, a, tv, j=0):
    sq = abs(math.cos(tv*1.8 + j))*0.8 + 0.2
    rect = skia.Rect(x - r*sq, y - r, x + r*sq, y + r)
    cv.drawOval(rect, glow(P['gold'], .4*a, 10)); cv.drawOval(rect, fill(P['gold'], .95*a))
    cv.drawOval(skia.Rect(x - r*sq*.68, y - r*.68, x + r*sq*.68, y + r*.68), stroke(P['gold_d'], .8*a, 2))

def car(cv, x, a, y=FLOOR-2):
    p = skia.Path()
    p.moveTo(x-125, y-16); p.lineTo(x-128, y-38); p.cubicTo(x-120, y-50, x-90, y-52, x-62, y-54)
    p.cubicTo(x-40, y-80, x-5, y-88, x+30, y-84); p.cubicTo(x+55, y-80, x+75, y-62, x+92, y-54)
    p.cubicTo(x+115, y-50, x+128, y-42, x+130, y-28); p.lineTo(x+128, y-16); p.close()
    cv.drawPath(p, glow(P['gold'], .3*a, 16)); cv.drawPath(p, fill((60, 50, 30), .55*a)); cv.drawPath(p, stroke(P['gold'], .95*a, 3.5))
    w = skia.Path(); w.moveTo(x-48, y-56); w.cubicTo(x-30, y-76, x-2, y-80, x+22, y-78); w.lineTo(x+60, y-56); w.close()
    cv.drawPath(w, fill((200, 220, 230), .35*a)); cv.drawPath(w, stroke(P['gold'], .7*a, 2))
    for wx in (x-78, x+80):
        cv.drawCircle(wx, y-16, 18, fill((20, 20, 24), a)); cv.drawCircle(wx, y-16, 18, stroke(P['gold'], a, 3.5))
        cv.drawCircle(wx, y-16, 7, fill(P['gold'], .9*a))
    cv.drawCircle(x+124, y-36, 5, fill((255, 245, 210), a)); cv.drawCircle(x+124, y-36, 14, glow((255, 240, 200), .5*a, 8))

def sparkles(cv, tv, a, x0, x1, y0, y1, n=9):
    for j in range(n):
        tw = max(0, math.sin(tv*3 + j*2.1))**8
        if tw > .05:
            sx, sy = x0 + (j*97) % max(1, (x1-x0)), y0 + (j*131) % max(1, (y1-y0))
            sp = stroke((255, 250, 230), tw*a, 2)
            cv.drawLine(sx-10, sy, sx+10, sy, sp); cv.drawLine(sx, sy-10, sx, sy+10, sp)

def dunya_pile(cv, tv, a, cx=945, pull=0.0, car_on=True):
    """Gold bars + floating cash + spinning coins (+ car). cx ≈ centre x (needs ~260 px). pull 0→1 leans toward the left."""
    if a <= 0.01: return
    dx = -18*pull
    if car_on: car(cv, cx + dx*0.5, a)
    by = 1215 + 8*math.sin(tv*1.3)
    for (ox, oy, w) in [(-40, 0, 84), (44, 0, 84), (2, -28, 84)]:
        gold_bar(cv, cx - 10 + ox + dx, by + oy, w, a)
    for j, (bx, bj, ang) in enumerate([(-85, 1040, -12), (20, 1000, 8), (60, 1110, -4)]):
        banknote(cv, cx + bx + dx + 6*math.sin(tv*1.1 + j), bj + 12*math.sin(tv*1.4 + j*2), ang + 6*math.sin(tv*0.9 + j), a)
    for j, (ox, cy, r) in enumerate([(-50, 935, 17), (85, 960, 14), (-95, 1150, 13), (105, 1190, 15)]):
        coin(cv, cx + ox + dx, cy + 10*math.sin(tv*1.6 + j), r, a, tv, j)
    sparkles(cv, tv, a*(1 + 0.5*pull), cx-115, cx+125, 920, 1340)

def desire_wisp(cv, x, y, a, tv):
    """Flickering warm light that someone chases (هوى)."""
    fl = 0.7 + 0.3*math.sin(tv*23)*math.sin(tv*7)
    cv.drawCircle(x, y, 26, glow(P['desire'], 0.55*a*fl, 16))
    cv.drawCircle(x, y, 7, fill((255, 215, 185), a*fl))

def flag(cv, x, a, tv, col=None, h=260):
    """A banner on a pole (false leader / misguidance being followed)."""
    col = col or P['gold']
    cv.drawLine(x, FLOOR-h-40, x, FLOOR-110, stroke(P['group'], 0.8*a, 5))
    p = skia.Path(); top = FLOOR-h-40
    p.moveTo(x, top)
    for i in range(1, 9):
        u = i/8; p.lineTo(x + 110*u, top + 8*math.sin(tv*4 + u*5) + 0)
    for i in range(8, -1, -1):
        u = i/8; p.lineTo(x + 110*u, top + 60 + 8*math.sin(tv*4 + u*5))
    p.close()
    cv.drawPath(p, glow(col, .35*a, 10)); cv.drawPath(p, fill(col, .9*a))

FIRE = (236, 126, 72)   # warm fire glow
def _flame(cv, x, base, w, h, sway, col, a, blur=0):
    p = skia.Path()
    p.moveTo(x - w/2, base)
    p.cubicTo(x - w*0.55, base - h*0.45, x + sway*0.4 - w*0.2, base - h*0.7, x + sway, base - h)
    p.cubicTo(x + sway*0.4 + w*0.25, base - h*0.65, x + w*0.6, base - h*0.4, x + w/2, base)
    p.close()
    pt = fill(col, a)
    if blur: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    cv.drawPath(p, pt)

def fire_pit(cv, tv, edge_x, a=1.0, flare=0.0, side=-1, height=230):
    """A pit of animated flames beyond a cliff edge (side=-1: pit left of edge_x). Draw in foreground() so falling
    figures sink into it; pair with cliff(cv, edge_x, side) in background(). Stylised flames — never show anyone burning."""
    if a <= 0.01: return
    x0, x1 = (0, edge_x) if side < 0 else (edge_x, W)
    k = a*(1 + 0.35*flare)
    # glow over the pit and onto the sky
    cv.drawOval(skia.Rect(x0-200, FLOOR-height*1.6, x1+80, FLOOR+160), glow((255, 120, 50), 0.28*k, 90))
    # burning interior
    cv.drawRect(skia.Rect(x0, FLOOR, x1, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR), (0, FLOOR+300)], [C((240, 120, 50), min(1, 0.9*a)), C((110, 32, 14), a), C((14, 6, 6), a)], [0, .3, 1])))
    n = max(5, int((x1 - x0)/34))
    for layer, (col, wk, hk, al) in enumerate([((200, 55, 25), 1.0, 1.0, 0.85), ((245, 120, 40), 0.75, 0.78, 0.9),
                                                ((255, 200, 90), 0.45, 0.5, 0.95), ((255, 244, 200), 0.2, 0.26, 0.9)]):
        for i in range(n + (1 if layer == 0 else 0)):
            ph = i*2.37 + layer*0.9
            x = lerp(x0 + 14, x1 - 14, (i + 0.5*(layer % 2))/max(1, n - 1 + (layer % 2)))
            if x > x1 - 8: continue
            hv = 0.7 + 0.5*((i*0.618 + layer*0.31) % 1)        # uneven heights, not a hedge
            h = hv*height*hk*(0.62 + 0.22*math.sin(tv*6.1 + ph) + 0.16*math.sin(tv*13.3 + ph*1.7))*(1 + 0.3*flare)
            w = 74*wk*(0.9 + 0.1*math.sin(tv*4 + ph))
            sway = 14*math.sin(tv*3.4 + ph) + 8*math.sin(tv*9.1 + ph)
            if layer == 0: _flame(cv, x, FLOOR + 60, w*1.3, h*1.05, sway, col, 0.5*k*al, blur=12)
            _flame(cv, x, FLOOR + 60, w, h + 30, sway, col, min(1, k*al))
    rnd = random.Random(11)
    for i in range(30):
        u, ph, sp = rnd.random(), rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.6)
        life = (tv*sp + u) % 1.0
        px = lerp(x0 + 10, x1 + 30, (i*0.618) % 1) + 22*math.sin(tv*1.7 + ph)
        py = FLOOR - 40 - life*(height*1.7)
        p = fill((255, 190, 110), math.sin(life*math.pi)*0.85*k)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.5))
        cv.drawCircle(px, py, 1.8 + (i % 3)*0.8, p)

def side_ray(cv, x_floor, a=1.0, w=300, col=None, tv=0, from_x=None):
    """A ray of light slanting down from the upper right onto the floor around x_floor (guidance reaching in)."""
    if a <= 0.01: return
    col = col or P['teal']; fx = from_x if from_x is not None else W + 260
    pth = skia.Path(); pth.moveTo(fx - 70, -80); pth.lineTo(fx + 140, -80)
    pth.lineTo(x_floor + w/2, FLOOR); pth.lineTo(x_floor - w/2, FLOOR); pth.close()
    br = 1 + 0.05*math.sin(tv*1.7)
    cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(fx, -80), (x_floor, FLOOR)], [C(col, 0.05*a), C(col, 0.30*a*br)])))
    core = skia.Path(); core.moveTo(fx, -80); core.lineTo(fx + 50, -80)
    core.lineTo(x_floor + w*0.18, FLOOR); core.lineTo(x_floor - w*0.18, FLOOR); core.close()
    gp = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(fx, -80), (x_floor, FLOOR)], [C((235, 250, 245), 0.0), C((235, 250, 245), 0.32*a)]))
    gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); cv.drawPath(core, gp)
    cv.drawOval(skia.Rect(x_floor - w*0.75, FLOOR - 18, x_floor + w*0.75, FLOOR + 18), glow(col, 0.55*a, 22))
    for j in range(14):                                       # dust motes drifting in the ray
        u = ((tv*0.07 + j*0.137) % 1.0)
        mx = lerp(fx + 30, x_floor, u) + 40*math.sin(j*2.1 + tv*0.8)
        my = lerp(-80, FLOOR - 30, u)
        cv.drawCircle(mx, my, 2.0, fill((235, 250, 245), 0.5*a*math.sin(u*math.pi)))

def run(ph):
    """Sprint cycle (use ph = tv*9). Leans forward, big strides, bent arms."""
    s = math.sin(ph)
    return dict(hip=94 + 4*math.cos(2*ph), torso=16, th1=42*s, sh1=42*s - 55*max(0, math.sin(ph + 1.4)),
                th2=-42*s, sh2=-42*s - 55*max(0, math.sin(ph + 1.4 + math.pi)),
                ua1=-45*s + 10, fa1=-45*s + 85, ua2=45*s + 10, fa2=45*s + 85, head=-6)

# (u along torso hip→shoulder, distance out from the back, radius) — unscaled
BURDEN = [(0.22, 24, 14), (0.55, 24, 15), (0.86, 22, 12), (0.38, 47, 13), (0.72, 46, 13), (0.12, 47, 11),
          (0.55, 67, 12), (0.28, 69, 10), (0.84, 65, 10), (0.44, 88, 10), (0.68, 86, 10), (0.2, 89, 9)]
STONE = (50, 54, 64)

def _stone_path(x, y, r, seed):
    rnd = random.Random(seed); p = skia.Path()
    for k in range(8):
        ang = k/8*2*math.pi + rnd.uniform(-0.2, 0.2); rr = r*rnd.uniform(0.78, 1.1)
        (p.moveTo if k == 0 else p.lineTo)(x + math.cos(ang)*rr, y + math.sin(ang)*rr*0.85)
    p.close(); return p

def burden_stones(cv, J, face, tv, appear, crack=None, gone=None):
    """Dark stones (sins) stacked on a figure's back; they follow its torso into any pose (incl. sujood).
    appear[i]: 0→1 (falls in from above and lands); crack[i]: 0→1 teal cracks; gone[i]: 0→1 crumbles into rising teal light."""
    hip, sh, s = J['hip'], J['sh'], J['s']
    dx, dy = sh[0]-hip[0], sh[1]-hip[1]; L = math.hypot(dx, dy) or 1; tx, ty = dx/L, dy/L
    nx, ny = (ty*face, -tx*face) if face else (ty, -tx)
    for i, (u, out, r) in enumerate(BURDEN):
        ap = appear[i] if i < len(appear) else 0
        if ap <= 0: continue
        g = gone[i] if gone else 0
        x = hip[0] + tx*u*L + nx*out*s; y = hip[1] + ty*u*L + ny*out*s
        y -= (1 - ease(ap))*520
        rs = r*s
        if g < 1:
            a = (1 - g)**1.3 * min(1, ap*3)
            cv.drawPath(_stone_path(x, y + 3, rs*1.05, i), fill((10, 12, 18), 0.5*a))
            cv.drawPath(_stone_path(x, y, rs, i), fill(STONE, a))
            cv.drawPath(_stone_path(x, y, rs, i), stroke((84, 90, 104), a, 2))
            c = crack[i] if crack else 0
            if c > 0:
                rnd = random.Random(100 + i); pth = skia.Path(); pth.moveTo(x, y)
                for k in range(3):
                    pth.lineTo(x + rnd.uniform(-rs, rs)*0.8*c, y + rnd.uniform(-rs, rs)*0.8*c)
                    pth.moveTo(x, y)
                cv.drawPath(pth, glow(P['teal'], 0.8*c*(1 - g), 4))
                cv.drawPath(pth, stroke((225, 250, 242), 0.9*c*(1 - g), 1.6))
        if g > 0:
            rnd = random.Random(200 + i)
            for k in range(10):
                vx, vy = rnd.uniform(-40, 40), rnd.uniform(-260, -120)
                px, py = x + vx*g + 10*math.sin(tv*2 + k), y + vy*g
                p = fill(P['teal'], 0.9*math.sin(min(1, g*1.1)*math.pi)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2))
                cv.drawCircle(px, py, 3.2*(1 - 0.5*g), p)

DUST = (150, 142, 128)
def dust_storm(cv, tv, a=1.0, y0=950, y1=1400, n=70, calm=None):
    """Wind-blown dust: fast streaks and grains moving right→left (fear, turmoil). a 0→1 = calm→storm.
    calm=(cx, r): a still, clear zone of radius r around cx (feathered edge) — e.g. sakina around believers."""
    if a <= 0.01: return
    rnd = random.Random(21)
    def k(x):
        if not calm or calm[1] < 2: return 1.0
        d = abs(x - calm[0]) / calm[1]
        return clamp((d - 0.7) / 0.5)
    for i in range(n):
        sp = rnd.uniform(500, 900); y = rnd.uniform(y0, y1); ph = rnd.random()
        x = W + 200 - ((tv*sp + ph*(W + 400)) % (W + 400))
        y += 12*math.sin(tv*3 + i)
        if i % 3 == 0:
            L = rnd.uniform(60, 160)
            cv.drawLine(x, y, x + L, y - 6, stroke(DUST, 0.28*a*k(x + L/2), 2))
        else:
            cv.drawCircle(x, y, rnd.uniform(1.2, 2.6), fill(DUST, 0.55*a*k(x)))
    haze = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0 - 200), (0, FLOOR)], [C(DUST, 0), C(DUST, 0.10*a)]))
    cv.drawRect(skia.Rect(0, y0 - 200, W, FLOOR), haze)
    if calm and calm[1] > 2:   # clear the haze inside the calm zone with a soft cool glow
        cv.drawOval(skia.Rect(calm[0] - calm[1], y0 - 120, calm[0] + calm[1], FLOOR + 30), glow(P['night'], 0.6*a, 60))

def soft_cloud(cv, x, y, a=1.0, w=300, col=(120, 135, 160)):
    """A light, calm cloud (creation in order), unlike dark_cloud."""
    if a <= 0.01: return
    for dx, dy, r in ((-0.3, 0.05, 0.22), (0.0, -0.06, 0.3), (0.3, 0.04, 0.24), (0.12, 0.1, 0.2), (-0.12, 0.1, 0.2)):
        cv.drawCircle(x + dx*w, y + dy*w, r*w, glow(col, 0.26*a, 22))

# ---------------- worries (dunya hardships) — muted, no people hurt ----------------
WORRY = (128, 120, 112)
def worry_money(cv, tv, cx, cy, a=1.0, u=0.0):
    """Open, empty wallet; coins and bills slipping out and falling. u: 0→1 progress."""
    if a <= 0.01: return
    r = skia.RRect.MakeRectXY(skia.Rect(cx-110, cy-60, cx+110, cy+60), 18, 18)
    cv.drawRRect(r, fill((70, 62, 58), a)); cv.drawRRect(r, stroke(WORRY, a, 4))
    cv.drawLine(cx-110, cy-10, cx+110, cy-10, stroke(WORRY, 0.7*a, 3))
    for j in range(6):
        t = (u*1.6 + j*0.17) % 1.0
        x = cx - 70 + j*28 + 20*math.sin(j*2 + tv)
        y = cy + 40 + t*300
        coin(cv, x, y, 13, a*(1 - t)*0.8, tv, j)
    for j in range(3):
        t = (u*1.2 + j*0.33) % 1.0
        banknote(cv, cx - 60 + j*60 + 30*math.sin(tv*1.3 + j), cy + 30 + t*280, 20*math.sin(tv*2 + j), a*(1 - t)*0.7, w=80)

def worry_family(cv, tv, cx, cy, a=1.0, u=0.0):
    """A house cracking in two; two small figures turning their backs and stepping apart."""
    if a <= 0.01: return
    sp = 40*ease(u)
    for side in (-1, 1):
        p = skia.Path(); ox = side*sp
        p.moveTo(cx + ox, cy - 150); p.lineTo(cx + ox + side*150, cy - 40); p.lineTo(cx + ox + side*120, cy - 40)
        p.lineTo(cx + ox + side*120, cy + 110); p.lineTo(cx + ox, cy + 110); p.close()
        cv.drawPath(p, fill((52, 50, 58), a)); cv.drawPath(p, stroke(WORRY, a, 4))
    crack = skia.Path(); crack.moveTo(cx, cy - 150)
    for k, (dx, dy) in enumerate(((-12, -100), (10, -50), (-8, 0), (12, 55), (0, 110))):
        crack.lineTo(cx + dx*(0.5 + u), cy + dy)
    cv.drawPath(crack, stroke((20, 22, 30), a, 5))
    for side in (-1, 1):
        figure(cv, cx + side*(40 + 70*ease(u)), dict(STAND, head=18), side, WORRY, a, s=0.62, glow_r=4, width=10)

def worry_war(cv, tv, cx, cy, a=1.0, u=0.0):
    """Damaged buildings with smoke rising and fire glowing behind them (no people)."""
    if a <= 0.01: return
    base = cy + 130
    fl = 0.6 + 0.4*max(0, math.sin(tv*5.3))**4
    cv.drawOval(skia.Rect(cx - 280, base - 260, cx + 280, base + 40), glow((230, 110, 50), 0.40*a*fl, 70))
    for j in range(6):                                       # smoke plumes
        t = (tv*0.22 + j*0.17) % 1.0
        sx = cx - 160 + (j % 4)*105 + 30*math.sin(tv*0.7 + j); sy = base - 200 - t*260
        cv.drawCircle(sx, sy, 34 + 60*t, glow((96, 92, 96), 0.55*a*(1 - t), 22))
    rnd = random.Random(31)
    for j, (bx, bw, bh) in enumerate(((-230, 80, 170), (-140, 95, 240), (-35, 70, 150), (45, 100, 210), (155, 85, 180))):
        x0, x1, top = cx + bx, cx + bx + bw, base - bh
        p = skia.Path(); p.moveTo(x0, base); p.lineTo(x0, top + rnd.uniform(0, 30))
        for q in range(4):                                     # broken roofline
            p.lineTo(x0 + bw*(q + 0.5)/4, top + rnd.uniform(-5, 45)); p.lineTo(x0 + bw*(q + 1)/4, top + rnd.uniform(0, 35))
        p.lineTo(x1, base); p.close()
        cv.drawPath(p, fill((38, 38, 46), a)); cv.drawPath(p, stroke(WORRY, 0.8*a, 3))
        for wy in range(int(top) + 50, int(base) - 20, 38):   # windows, a few lit by fire
            for wx in (x0 + bw*0.28, x0 + bw*0.62):
                lit = rnd.random() < 0.25
                cv.drawRect(skia.Rect(wx - 8, wy - 10, wx + 8, wy + 10),
                            fill((235, 130, 60) if lit else (20, 20, 26), a*(0.5*fl if lit else 0.9)))
    cv.drawLine(cx - 260, base, cx + 260, base, stroke(WORRY, 0.6*a, 3))

# ---------------- thought bubbles (what a person is worrying about) ----------------
_TXT = {}
def text_image(text, size=30, col=(230, 232, 236), font='Tajawal-Medium.ttf', rtl=True):
    """Arabic-shaped text (Raqm) as a skia image, cached."""
    key = (text, size, col, font)
    if key not in _TXT:
        from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
        import os as _os, numpy as _np
        f = _F.truetype(_os.path.join(_os.path.dirname(__file__), '..', 'fonts', font), size, layout_engine=_F.Layout.RAQM)
        kw = dict(direction='rtl', language='ar') if rtl else {}
        l, t, r, b = f.getbbox(text, **kw)
        im = _I.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
        _D.Draw(im).text((4 - l, 4 - t), text, font=f, fill=tuple(col) + (255,), **kw)
        arr = _np.ascontiguousarray(_np.asarray(im))
        _TXT[key] = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
    return _TXT[key]

def draw_text_center(cv, img, x, y, a=1.0):
    p = skia.Paint(); p.setAlphaf(max(0, min(1, a)))
    cv.drawImage(img, x - img.width()/2, y - img.height()/2, skia.SamplingOptions(skia.FilterMode.kLinear), p)

def icon_money(cv, tv, x, y, a):
    r = skia.RRect.MakeRectXY(skia.Rect(x-34, y-26, x+34, y+10), 7, 7)
    cv.drawRRect(r, fill((86, 74, 66), a)); cv.drawRRect(r, stroke((160, 150, 140), a, 2.5))
    cv.drawLine(x-34, y-12, x+34, y-12, stroke((160, 150, 140), 0.7*a, 2))
    for j in range(3):
        t = (tv*0.7 + j/3) % 1
        coin(cv, x - 16 + j*16, y + 14 + t*30, 6, a*(1 - t), tv, j)

def icon_family(cv, tv, x, y, a):
    sp = 4 + 3*math.sin(tv*1.5)
    for side in (-1, 1):
        p = skia.Path(); ox = x + side*sp
        p.moveTo(ox, y-34); p.lineTo(ox + side*36, y-8); p.lineTo(ox + side*28, y-8); p.lineTo(ox + side*28, y+28); p.lineTo(ox, y+28); p.close()
        cv.drawPath(p, fill((60, 58, 68), a)); cv.drawPath(p, stroke((160, 150, 140), a, 2.5))
    c = skia.Path(); c.moveTo(x, y-34); c.lineTo(x-4, y-14); c.lineTo(x+3, y+2); c.lineTo(x-2, y+28)
    cv.drawPath(c, stroke((18, 20, 28), a, 3))

def icon_war(cv, tv, x, y, a):
    fl = 0.6 + 0.4*max(0, math.sin(tv*5.3))**4
    cv.drawCircle(x, y + 4, 40, glow((230, 110, 50), 0.45*a*fl, 16))
    for j in range(3):
        t = (tv*0.3 + j/3) % 1
        cv.drawCircle(x - 14 + j*14, y - 18 - t*22, 7 + 9*t, glow((110, 106, 110), 0.6*a*(1 - t), 6))
    for bx, bw, bh in ((-34, 18, 34), (-14, 22, 48), (10, 16, 28), (26, 14, 40)):
        p = skia.Path(); x0 = x + bx; base = y + 26
        p.moveTo(x0, base); p.lineTo(x0, base - bh); p.lineTo(x0 + bw*0.5, base - bh + 8); p.lineTo(x0 + bw, base - bh - 3); p.lineTo(x0 + bw, base); p.close()
        cv.drawPath(p, fill((40, 40, 48), a)); cv.drawPath(p, stroke((150, 142, 135), 0.8*a, 2))

ICONS = dict(money=icon_money, family=icon_family, war=icon_war)

def thought_bubble(cv, tv, x, y, head_x, head_y, a, icon, label=None, pop=1.0, j=0, light=False):
    """Cloud-shaped thought bubble at (x, y) with trailing dots down to the head; icon inside, optional label above.
    pop: 0→1 scale-in (or 1→0 to burst). light=True: pale bubble (for dark icons such as 'scribble')."""
    if a <= 0.01: return
    s = 0.4 + 0.6*ease(pop); bob = 4*math.sin(tv*1.6 + j)
    y += bob
    col, edge = ((206, 210, 218), (120, 126, 140)) if light else ((44, 48, 60), (150, 156, 170))
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    puffs = [(-48, 6, 30), (-22, -16, 34), (14, -20, 34), (46, -2, 30), (30, 22, 28), (-8, 24, 30), (-38, 22, 24)]
    shape = skia.Path()
    for (dx, dy, r) in puffs:
        c = skia.Path(); c.addCircle(dx, dy, r)
        shape = skia.Op(shape, c, skia.PathOp.kUnion_PathOp) or shape
    cv.drawPath(shape, fill(col, a)); cv.drawPath(shape, stroke(edge, 0.8*a, 3))
    if icon == 'scribble': icon_scribble(cv, tv, 0, 2, a, seed=j)
    else: ICONS[icon](cv, tv, 0, 2, a)
    cv.restore()
    for k, (u, r) in enumerate(((0.35, 9), (0.62, 6), (0.85, 4))):     # trailing dots to the head
        px, py = lerp(x, head_x, u), lerp(y + 50*s, head_y - 30, u)
        cv.drawCircle(px, py, r*s, fill(edge, 0.7*a)); cv.drawCircle(px, py, (r - 1.5)*s, fill(col, 0.95*a))
    if label: draw_text_center(cv, text_image(label, 30), x, y - 70*s, a*ease(pop))

_SCRIBBLE = {}
def icon_scribble(cv, tv, x, y, a, seed=0, r=44, col=(26, 28, 36)):
    """A restless tangle of loops — a crowded, overwhelmed mind. Keeps moving."""
    if seed not in _SCRIBBLE:
        rnd = random.Random(seed); pts = []
        for k in range(10):
            cx, cy = rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.2)
            rx, ry, rot = rnd.uniform(0.4, 0.85), rnd.uniform(0.3, 0.65), rnd.uniform(0, math.pi)
            a0 = rnd.uniform(0, 6.28)
            span = rnd.uniform(0.95, 1.2)
            for m in range(40):
                th = a0 + m/39*2*math.pi*span
                ex, ey = rx*math.cos(th), ry*math.sin(th)
                pts.append((cx + ex*math.cos(rot) - ey*math.sin(rot), cy + ex*math.sin(rot) + ey*math.cos(rot), rnd.random()*6.28))
        _SCRIBBLE[seed] = pts
    p = skia.Path(); spin = 0.35*math.sin(tv*1.3 + seed)
    cs, sn = math.cos(spin), math.sin(spin)
    q = []
    for k, (px, py, ph) in enumerate(_SCRIBBLE[seed]):
        px += 0.035*math.sin(tv*5 + ph); py += 0.035*math.cos(tv*4.3 + ph)      # jitter: never still
        q.append((x + r*(px*cs - py*sn), y + r*(px*sn + py*cs)))
    p.moveTo(*q[0])
    for k in range(1, len(q) - 1):                                              # smooth curve through midpoints
        mx, my = (q[k][0] + q[k+1][0])/2, (q[k][1] + q[k+1][1])/2
        p.quadTo(q[k][0], q[k][1], mx, my)
    cv.drawPath(p, stroke(col, a, 1.8))
ICONS['scribble'] = icon_scribble

# ---------------- trapped / a way out ----------------
WALL = (34, 38, 50); WALL_E = (70, 76, 92)
def door_path(cx, w, h=300):
    """Doorway outline: straight sides down to the floor, arched top."""
    p = skia.Path(); r = w/2
    p.moveTo(cx - r, FLOOR + 2); p.lineTo(cx - r, FLOOR - h + r)
    p.arcTo(skia.Rect(cx - r, FLOOR - h, cx + r, FLOOR - h + 2*r), 180, 180, False)
    p.lineTo(cx + r, FLOOR + 2); p.close()
    return p

def stone_wall(cv, x0, x1, top, a=1.0, door=None):
    """A tall dark wall from FLOOR up to `top`, with faint brick lines. door=(cx, w, glow_a): an arched opening of light."""
    if a <= 0.01: return
    r = skia.Rect(x0, top, x1, FLOOR)
    cv.save()
    if door and door[1] > 1:
        cx, dw, _ = door
        cv.clipPath(door_path(cx, dw), skia.ClipOp.kDifference, True)
    cv.drawRect(r, fill(WALL, a))
    for k, y in enumerate(range(int(top) + 34, FLOOR, 34)):
        cv.drawLine(x0, y, x1, y, stroke(WALL_E, 0.35*a, 1.5))
        off = 0 if k % 2 else (x1 - x0)/2
        for x in range(int(x0 + off % 60), int(x1), 60):
            cv.drawLine(x, y - 34, x, y, stroke(WALL_E, 0.25*a, 1.5))
    cv.drawRect(r, stroke(WALL_E, 0.8*a, 3))
    cv.restore()

def door_light(cv, cx, w, a=1.0, tv=0, spill_dir=-1):
    """Light pouring through an arched opening (cx, width w) — مخرجا. spill_dir: which way the light spills on the floor."""
    if a <= 0.01 or w < 1: return
    dp = door_path(cx, w)
    cv.drawPath(dp, glow(P['teal'], 0.5*a, 40))
    cv.drawPath(dp, fill((228, 248, 240), 0.92*a))
    cv.drawPath(dp, stroke((150, 200, 185), 0.9*a, 4))
    sp = skia.Path(); sp.moveTo(cx, FLOOR - 300); sp.lineTo(cx, FLOOR)
    sp.lineTo(cx + spill_dir*520, FLOOR); sp.lineTo(cx + spill_dir*60, FLOOR - 300); sp.close()
    cv.drawPath(sp, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(cx, 0), (cx + spill_dir*520, 0)], [C(P['teal'], 0.28*a), C(P['teal'], 0)])))

def wall_crack(cv, x, y0, y1, a=1.0, tv=0, col=None):
    """A jagged crack in a wall with warm light leaking through (temptation)."""
    if a <= 0.01: return
    col = col or P['desire']; fl = 0.8 + 0.2*math.sin(tv*9)
    p = skia.Path(); p.moveTo(x, y0); rnd = random.Random(4)
    n = 7
    for k in range(1, n + 1):
        p.lineTo(x + rnd.uniform(-9, 9), lerp(y0, y1, k/n))
    cv.drawPath(p, glow(col, 0.6*a*fl, 10)); cv.drawPath(p, stroke((255, 210, 160), 0.9*a*fl, 3))

def bribe_hand(cv, tv, x_wall, y, reach, a=1.0, side=1):
    """A shadowy arm reaching out of a crack, holding out a stack of cash (a bribe — a haram shortcut). reach 0→1."""
    if a <= 0.01 or reach <= 0.01: return
    L = 200*ease(reach); wob = 6*math.sin(tv*2.6)
    hx, hy = x_wall + side*L, y + wob
    cv.drawLine(x_wall, y + 8, hx, hy, glow((255, 170, 110), 0.25*a, 10))
    cv.drawLine(x_wall, y + 8, hx, hy, stroke((22, 22, 28), a, 20))
    cv.drawLine(x_wall, y + 8, hx, hy, stroke((90, 82, 84), 0.8*a, 2))
    for j in range(4):                                         # a thick stack of notes, glinting
        banknote(cv, hx + side*34, hy - 6 - j*7, -5*side + j*2, a, w=110)
    sparkles(cv, tv, a, hx - 10, hx + side*90, hy - 60, hy + 10, n=7)
    cv.drawCircle(hx + side*6, hy, 17, fill((26, 26, 32), a))   # fist around the notes
    cv.drawCircle(hx + side*6, hy, 17, stroke((90, 82, 84), 0.8*a, 2))

def tempting_door(cv, tv, cx, w, a=1.0, label=None):
    """A doorway glowing with warm, flickering light — a haram way out. Draw on top of its wall."""
    if a <= 0.01 or w < 1: return
    fl = 0.8 + 0.12*math.sin(tv*9) + 0.08*math.sin(tv*23)
    dp = door_path(cx, w, 280)
    cv.drawPath(dp, glow(P['desire'], 0.6*a*fl, 34))
    cv.drawPath(dp, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR - 280), (0, FLOOR)], [C((255, 196, 120), a*fl), C((200, 90, 50), a)])))
    cv.drawPath(dp, stroke((255, 210, 160), 0.8*a, 3))
    sparkles(cv, tv, a, cx - w/2, cx + w/2, FLOOR - 260, FLOOR - 20, n=6)
    if label: draw_text_center(cv, text_image(label, 40, (255, 196, 140)), cx, FLOOR - 330, a)

def mosque(cv, x, y, s=1.0, a=1.0, col=None):
    """Mosque silhouette (dome + minaret) standing on y, centred at x — a goal of deen / Allah's pleasure."""
    if a <= 0.01: return
    col = col or P['teal']
    p = skia.Path()
    p.addRect(skia.Rect(x - 80*s, y - 70*s, x + 80*s, y))                       # hall
    p.addOval(skia.Rect(x - 58*s, y - 150*s, x + 58*s, y - 40*s))                 # dome
    p.addRect(skia.Rect(x + 96*s, y - 210*s, x + 118*s, y))                       # minaret
    p.addRect(skia.Rect(x + 90*s, y - 160*s, x + 124*s, y - 150*s))               # balcony
    tip = skia.Path(); tip.moveTo(x + 94*s, y - 210*s); tip.lineTo(x + 107*s, y - 250*s); tip.lineTo(x + 120*s, y - 210*s); tip.close()
    p.addPath(tip)
    cv.drawPath(p, glow(col, 0.55*a, 26))
    cv.drawPath(p, fill((205, 238, 228), 0.85*a))
    door = skia.Path(); door.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - 16*s, y - 44*s, x + 16*s, y), 16*s, 16*s))
    cv.drawPath(door, fill(col, 0.9*a))
    cv.drawLine(x, y - 150*s, x, y - 172*s, stroke((205, 238, 228), 0.9*a, 3*s))
    cv.drawCircle(x, y - 178*s, 6*s, stroke((205, 238, 228), 0.9*a, 2.5*s))     # crescent-ish finial

def alarm_clock(cv, tv, x, y, a=1.0, ring=1.0, s=1.0):
    """A ringing alarm clock (waking for Fajr). ring 0→1 = shaking + sound arcs."""
    if a <= 0.01: return
    sh = 4*ring*math.sin(tv*60)
    x += sh
    for side in (-1, 1):
        cv.drawCircle(x + side*20*s, y - 30*s, 10*s, fill((210, 214, 224), a))
    cv.drawCircle(x, y, 30*s, fill((200, 204, 216), a)); cv.drawCircle(x, y, 24*s, fill((30, 34, 46), a))
    cv.drawLine(x, y, x, y - 16*s, stroke((220, 224, 234), a, 3*s)); cv.drawLine(x, y, x + 11*s, y + 4*s, stroke((220, 224, 234), a, 3*s))
    cv.drawLine(x - 18*s, y + 26*s, x - 24*s, y + 36*s, stroke((200, 204, 216), a, 4*s))
    cv.drawLine(x + 18*s, y + 26*s, x + 24*s, y + 36*s, stroke((200, 204, 216), a, 4*s))
    if ring > 0:
        for k in range(1, 3):
            r = (36 + 14*k)*s
            for side in (-1, 1):
                arc = skia.Path(); arc.addArc(skia.Rect(x - r, y - r, x + r, y + r), (-40 if side > 0 else 140) + 0, 80)
                cv.drawPath(arc, stroke((230, 232, 240), 0.6*a*ring*(0.5 + 0.5*math.sin(tv*20 + k)), 2.5*s))

def phone_glow(cv, tv, x, y, a=1.0, s=1.0):
    """A glowing phone screen hovering — a temptation for the eyes. Warm, flickering; no content shown."""
    if a <= 0.01: return
    fl = 0.85 + 0.15*math.sin(tv*7)
    r = skia.RRect.MakeRectXY(skia.Rect(x - 34*s, y - 60*s, x + 34*s, y + 60*s), 10*s, 10*s)
    cv.drawRRect(r, glow(P['desire'], 0.6*a*fl, 30))
    cv.drawRRect(r, fill((24, 22, 30), a))
    inner = skia.RRect.MakeRectXY(skia.Rect(x - 28*s, y - 50*s, x + 28*s, y + 50*s), 6*s, 6*s)
    cv.drawRRect(inner, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, y - 50*s), (0, y + 50*s)], [C((255, 190, 130), a*fl), C((220, 100, 90), a*fl)])))
    sparkles(cv, tv, a, x - 40*s, x + 40*s, y - 70*s, y + 70*s, n=4)

# ---------------- world change: night/storm → dawn garden (one value u 0→1) ----------------
_SKY_N = [(9, 14, 26), (16, 25, 40), (19, 29, 46), (22, 32, 52)]
_SKY_D = [(24, 32, 62), (62, 56, 98), (182, 122, 116), (246, 190, 134)]
def _mix(c0, c1, u): return tuple(lerp(a, b, u) for a, b in zip(c0, c1))

def dawn_sky(cv, tv, u, sun_x=780, star_a=1.0):
    """Whole sky shifts from night (u=0) to a warm dawn (u=1); the upper sky stays dark enough for white text.
    Stars fade out and a sun rises behind the hills."""
    cols = [_mix(a, b, u) for a, b in zip(_SKY_N, _SKY_D)]
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, FLOOR)], [C(c) for c in cols], [0, .5, .82, 1])))
    cv.drawRect(skia.Rect(0, FLOOR, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, FLOOR), (0, H)], [C(_mix((22, 32, 52), (84, 64, 62), u)), C((6, 9, 16))])))
    if star_a*(1 - u) > 0.02: stars(cv, tv, a=star_a*(1 - u))
    if u > 0.01:
        sy = FLOOR - 120 - 170*ease(u)
        cv.drawCircle(sun_x, sy, 520, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (sun_x, sy), 520, [C((255, 214, 160), 0.42*u), C((255, 190, 140), 0.12*u), C((255, 190, 140), 0)], [0, .45, 1])))
        cv.drawCircle(sun_x, sy, 52, glow((255, 236, 190), 0.6*u, 18))
        cv.drawCircle(sun_x, sy, 46, fill((255, 240, 205), 0.95*u))

def _ridge(base, amp, f, ph, x):
    return base - amp*(0.55 + 0.3*math.sin(x*f + ph) + 0.15*math.sin(x*f*2.3 + ph*1.7))

HILL_LAYERS = [   # base y, amplitude, frequency, phase, night colour, dawn colour
    (FLOOR - 170, 90, 0.0042, 0.6, (20, 28, 45), (118, 90, 122)),
    (FLOOR - 95, 70, 0.0061, 2.1, (16, 23, 37), (74, 86, 96)),
]
def hills(cv, u, layers=HILL_LAYERS, sway=0.0):
    """Rolling hills for depth (draw after dawn_sky, before the near ground)."""
    for (base, amp, f, ph, cn, cd) in layers:
        p = skia.Path(); p.moveTo(-10, FLOOR + 2)
        for x in range(-10, W + 21, 20): p.lineTo(x, _ridge(base, amp, f, ph + sway, x))
        p.lineTo(W + 20, FLOOR + 2); p.close()
        cv.drawPath(p, fill(_mix(cn, cd, u), 1))

def near_slopes(cv, u, left=260, right=860, h=150):
    """Foreground slopes at both edges; the middle stays flat (figures stand on FLOOR)."""
    col = _mix((13, 19, 31), (38, 66, 52), u); edge = _mix((60, 70, 90), (150, 200, 140), u)
    for side in (-1, 1):
        p = skia.Path()
        if side < 0:
            p.moveTo(-10, FLOOR - h); p.cubicTo(left*0.45, FLOOR - h*0.95, left*0.7, FLOOR - 4, left, FLOOR + 1); p.lineTo(-10, FLOOR + 1)
        else:
            p.moveTo(W + 10, FLOOR - h*0.8); p.cubicTo(W - (W - right)*0.45, FLOOR - h*0.75, right + (W - right)*0.3, FLOOR - 4, right, FLOOR + 1); p.lineTo(W + 10, FLOOR + 1)
        p.close()
        cv.drawPath(p, fill(col, 1)); cv.drawPath(p, stroke(edge, 0.35, 2))

def glow_flower(cv, x, y, s, a, tv=0.0, col=(250, 214, 150), j=0):
    """A small glowing flower; s 0→1 grows the stem and opens the petals."""
    if a <= 0.01 or s <= 0.01: return
    st = 34*s; hx, hy = x + 3*math.sin(tv*1.3 + j), y - st
    cv.drawLine(x, y, hx, hy, stroke((120, 190, 130), 0.9*a, 3))
    cv.drawLine(x, y - st*0.45, x - 10*s, y - st*0.6, stroke((120, 190, 130), 0.8*a, 2.5))
    pr = 9*ease(seg(s, 0.4, 1.0))
    if pr > 0.3:
        cv.drawCircle(hx, hy, pr*2.4, glow(col, 0.45*a, 10))
        for k in range(5):
            ang = k*1.2566 + j
            cv.drawCircle(hx + math.cos(ang)*pr, hy + math.sin(ang)*pr, pr*0.62, fill(col, 0.95*a))
        cv.drawCircle(hx, hy, pr*0.5, fill((255, 246, 220), a))

FLOWER_COLS = [(250, 214, 150), (244, 170, 176), (190, 214, 250), (232, 236, 190), (143, 211, 193)]
def garden(cv, tv, u, ox=W/2, seed=5, n=46, y=FLOOR, x0=-20, x1=W + 20, spread=0.55):
    """Grass and glowing flowers bloom outward from x=ox as u goes 0→1 (a wave, not all at once)."""
    if u <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1); d = abs(x - ox)/W
        g = ease(clamp((u - d*spread)/0.35))
        if g <= 0: continue
        if i % 3:
            for b in range(3):
                bx = x + (b - 1)*5; lean = 6*math.sin(tv*1.5 + i + b)
                cv.drawLine(bx, y + 1, bx + lean*g, y - (12 + 8*b % 14)*g, stroke((110, 176, 118), 0.85, 2.2))
        else:
            glow_flower(cv, x, y + 1, g, 1.0, tv, FLOWER_COLS[i % len(FLOWER_COLS)], i)

def round_tree(cv, x, y, s, a=1.0, leaf=(96, 160, 112), fruit=None, fruit_a=1.0, bare=0.0):
    """Simple rounded tree. s 0→1 grows it; bare 0→1 withers the crown (leaves fall, colour fades); fruit = colour of fruits."""
    if s <= 0.01 or a <= 0.01: return
    h = 190*s
    cv.drawLine(x, y, x, y - h, stroke((92, 74, 62), a, 9*s))
    cv.drawLine(x, y - h*0.55, x - 40*s, y - h*0.85, stroke((92, 74, 62), a, 5*s))
    cv.drawLine(x, y - h*0.65, x + 44*s, y - h*0.92, stroke((92, 74, 62), a, 5*s))
    crown = (1 - bare)
    if crown > 0.01:
        lc = _mix((70, 76, 70), leaf, crown)
        for (dx, dy, r) in ((0, -1.05, .42), (-.33, -.85, .3), (.35, -.88, .32), (-.12, -1.25, .3), (.2, -1.2, .28)):
            cv.drawCircle(x + dx*h, y + dy*h, r*h*(0.6 + 0.4*crown), fill(lc, 0.92*a*crown**0.6))
        if fruit:
            rnd = random.Random(int(x))
            for k in range(7):
                fx, fy = x + rnd.uniform(-.38, .38)*h, y - rnd.uniform(.8, 1.35)*h
                cv.drawCircle(fx, fy, 8*s, glow(fruit, 0.5*a*fruit_a, 6)); cv.drawCircle(fx, fy, 6.5*s, fill(fruit, a*fruit_a))

def light_rain(cv, tv, a=1.0, x0=0, x1=W, n=70):
    """Rain turned into slowly falling glowing particles (mercy)."""
    rnd = random.Random(9)
    for i in range(n):
        x = rnd.uniform(x0, x1); sp = rnd.uniform(60, 140)
        y = (rnd.uniform(0, FLOOR) + tv*sp) % FLOOR
        cv.drawCircle(x + 6*math.sin(tv + i), y, 2.2, fill((240, 238, 210), 0.7*a*math.sin(math.pi*y/FLOOR)))
