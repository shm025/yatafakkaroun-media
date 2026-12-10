"""Al-Kahf 18:109 (Friday reel) — قُل لَّوْ كَانَ ٱلْبَحْرُ مِدَادًا لِّكَلِمَٰتِ رَبِّى لَنَفِدَ ٱلْبَحْرُ قَبْلَ أَن تَنفَدَ كَلِمَٰتُ رَبِّى وَلَوْ جِئْنَا بِمِثْلِهِۦ مَدَدًا
Concept: the whole sea turns to ink; endless brush-strokes of golden light rise out of it into the sky; the sea runs dry —
the light never stops; a second sea pours in and runs dry too. The words of Allah are shown only as light (no letters).
 hook (frame 1)   «ماذا لو صار البحر كلّه حبرًا؟» over a wide, bright sunrise sea with a glittering sun path; "you" on the beach.
 لو كان البحر     he looks out at the sea and gestures to it.
 مدادا            one drop of ink falls into the sea and spreads until the whole ocean is deep ink with gold glints.
 لكلمات ربي       tapered brush-strokes of golden light rise and curl out of the ink, more and more.
 لنفد البحر       the sea sinks back to the horizon, showing a rippled seabed with rocks.
 قبل أن تنفد كلمات ربي  the sea is gone — the strokes keep rising from the horizon; he looks up in awe.
 ولو جئنا بمثله مددا  a second sea of ink floods in from the horizon and drains into the light as well; on «مددا»
                  he goes down into sujood, then kneels in du'a.
 ending           Jum'ah card: «اليوم الجمعة… لا تنسَ قراءة سورة الكهف» + «أضاء له من النور ما بين الجمعتين».
Words: 0 قل 1 لو 2 كان 3 البحر 4 مدادا 5 لكلمات 6 ربي 7 لنفد 8 البحر 9 قبل 10 أن 11 تنفد 12 كلمات 13 ربي 14 ولو 15 جئنا 16 بمثله 17 مددا
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 6.2
END_CTA = 'أرسلها لمن تحب… واقرأ الكهف اليوم'

HORIZON = 1035
SUN = (820, HORIZON - 26)
BEACH_X = 300            # the beach ends about here; the sea lies to the right
YOU = 165
GOLD = (255, 214, 150)
DROP = (640, HORIZON + 120)

def plan(T):
    return dict(drop=T[4] - 0.55, ink0=T[4], ink1=T[5] + 0.8, rib0=T[5], drain0=T[7], drain1=T[9] + 0.4, awe=T[9],
                refill0=T[15] - 0.2, refill1=T[16] + 0.2, drain2=T[16] + 0.4, sj=T[17] + 0.2, card=T[17] + 3.4)

def waterline(ta, q):
    """y of the water's near edge: FLOOR = full sea, HORIZON = dry."""
    y = lerp(FLOOR, HORIZON + 3, ease(seg(ta, q['drain0'], q['drain1'])))
    y = lerp(y, FLOOR, ease(seg(ta, q['refill0'], q['refill1'])))
    if ta > q['drain2']: y = lerp(y, HORIZON + 90, ease(seg(ta, q['drain2'], q['drain2'] + 5.0)))
    return y

def ink_on(ta, q): return ease(seg(ta, q['ink0'], q['ink1']))

def _sea_path(wl):
    p = skia.Path(); p.moveTo(BEACH_X - 40 - 60*(wl - HORIZON)/(FLOOR - HORIZON), wl)
    p.lineTo(BEACH_X + 70, HORIZON); p.lineTo(W + 10, HORIZON); p.lineTo(W + 10, wl); p.close()
    return p

def _water(cv, tv, wl, ink, rnd_seed=3):
    """The sea surface between the horizon and the waterline. ink=False: sunlit sea; True: ink sea with gold glints."""
    p = _sea_path(wl)
    top, bot = ((26, 22, 56), (8, 8, 22)) if ink else ((156, 200, 216), (22, 90, 122))
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, FLOOR)], [C(top), C(bot)])))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    for i in range(14):          # perspective wave rows, dense near the horizon
        f = (i + 1)/15; y = HORIZON + (FLOOR - HORIZON)*f**1.7 + 3*math.sin(tv*1.3 + i)
        pp = skia.Path(); pp.moveTo(-10, y)
        for x in range(-10, W + 30, 30): pp.lineTo(x, y + (2 + 5*f)*math.sin(x*0.018/(0.4 + f) + tv*1.6 + i))
        cv.drawPath(pp, stroke((96, 90, 150) if ink else (196, 230, 238), 0.22 + 0.2*f, 1 + 2*f))
    rnd = random.Random(rnd_seed)  # the sun's glittering path
    for i in range(90):
        f = rnd.random()**1.4; y = HORIZON + 4 + (FLOOR - HORIZON)*f
        spread = 30 + 200*f; x = SUN[0] + rnd.uniform(-spread, spread)
        L = 5 + 34*f; tw = 0.5 + 0.5*math.sin(tv*5 + i*1.7)
        col = (255, 210, 130) if ink else (255, 246, 224)
        cv.drawLine(x - L/2, y, x + L/2, y, stroke(col, 0.8*tw*(1 - 0.5*abs(x - SUN[0])/max(spread, 1)), 1.5 + 2*f))
    cv.restore()

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    dawn_sky(cv, tv, 1.0, sun_x=SUN[0], star_a=0.0)
    cv.drawCircle(*SUN, 320, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(SUN, 320, [C((255, 220, 170), 0.45), C((255, 200, 150), 0)])))
    cv.drawCircle(*SUN, 46, fill((255, 240, 205), 1))
    wl = waterline(ta, q)
    # seabed: rippled sand with rocks (shows as the sea drains)
    bed = skia.Path(); bed.moveTo(BEACH_X - 100, FLOOR); bed.lineTo(BEACH_X + 70, HORIZON); bed.lineTo(W + 10, HORIZON); bed.lineTo(W + 10, FLOOR); bed.close()
    cv.drawPath(bed, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, FLOOR)], [C((156, 128, 110)), C((98, 78, 66))])))
    if wl < FLOOR - 2:
        cv.save(); cv.clipPath(bed, skia.ClipOp.kIntersect, True)
        for i in range(16):
            f = (i + 1)/17; y = HORIZON + (FLOOR - HORIZON)*f**1.6
            pp = skia.Path(); pp.moveTo(-10, y)
            for x in range(-10, W + 30, 24): pp.lineTo(x, y + (2 + 4*f)*math.sin(x*0.03/(0.4 + f) + i))
            cv.drawPath(pp, stroke((182, 152, 124), 0.35, 1 + 1.5*f))
        rnd = random.Random(21)
        for i in range(9):
            x = rnd.uniform(BEACH_X + 60, W - 30); f = rnd.uniform(0.15, 0.95); y = HORIZON + (FLOOR - HORIZON)*f; r = 6 + 26*f
            cv.drawOval(skia.Rect(x - r, y - r*0.55, x + r, y + r*0.15), fill((70, 60, 58), 1))
            cv.drawOval(skia.Rect(x - r*0.7, y - r*0.5, x + r*0.4, y - r*0.2), fill((112, 100, 94), 0.7))
        cv.restore()
    # the sea: sunlit, then ink spreading out from where the drop fell
    if wl > HORIZON + 2:
        _water(cv, tv, wl, False)
        e = ink_on(ta, q)
        if e > 0:
            oval = skia.Rect(DROP[0] - 1600*e, DROP[1] - 420*e, DROP[0] + 1600*e, DROP[1] + 420*e)
            cv.save()
            if e < 1: cv.clipPath(skia.Path.Oval(oval), skia.ClipOp.kIntersect, True)
            _water(cv, tv, wl, True, 7)
            cv.restore()
            if e < 1:
                cv.save(); cv.clipPath(_sea_path(wl), skia.ClipOp.kIntersect, True)
                cv.drawOval(oval, glow_stroke(GOLD, 0.6*(1 - e), 4, 10)); cv.restore()
        if wl < FLOOR - 4:       # glossy edge where water meets sand
            cv.drawLine(BEACH_X - 40, wl, W, wl, glow_stroke((255, 236, 200), 0.45, 2.5, 6))
        rf = seg(ta, q['refill0'], q['refill1'])
        if 0 < rf < 1:           # the second sea floods in from the horizon
            yb = lerp(HORIZON, FLOOR, ease(rf))
            cv.drawLine(BEACH_X - 40, yb, W, yb, glow_stroke((255, 240, 210), 0.8*(1 - rf), 6, 14))
    # the beach in the foreground, grass tufts
    beach = skia.Path(); beach.moveTo(-10, HORIZON + 40); beach.cubicTo(110, HORIZON + 20, 220, HORIZON + 50, BEACH_X + 70, HORIZON)
    beach.lineTo(BEACH_X - 100, FLOOR + 2); beach.lineTo(-10, FLOOR + 2); beach.close()
    cv.drawPath(beach, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, FLOOR)], [C((216, 186, 142)), C((168, 136, 100))])))
    for i, (x, h) in enumerate(((40, 26), (72, 18), (252, 22), (122, 14))):
        for b in range(4):
            cv.drawLine(x + b*4, FLOOR, x + b*4 + 6*math.sin(tv*1.4 + i + b), FLOOR - h - (3*b) % 9, stroke((120, 150, 90), 0.9, 2))
    if wl > FLOOR - 30:          # foam sliding up the sand
        for i in range(4):
            u = (tv*0.3 + i/4) % 1
            x = BEACH_X - 80 + 50*math.sin(math.pi*u)
            col = (245, 250, 252) if ink_on(ta, q) < 0.9 else (255, 226, 180)
            cv.drawLine(x, FLOOR - 4 - 18*u, x + 220, FLOOR - 6 - 18*u, stroke(col, 0.45*math.sin(math.pi*u), 3))

STROKES = []
_r = random.Random(17)
for i in range(30):
    STROKES.append(dict(t=i*0.5 + _r.uniform(0, 0.3), x=_r.uniform(BEACH_X + 110, W - 30), top=_r.uniform(560, 900),
                        sway=_r.uniform(70, 200)*(1 if i % 2 else -1), curl=_r.uniform(0.6, 1.6), ph=_r.uniform(0, 6),
                        w=_r.uniform(7, 15)))

def brush_strokes(cv, ta, tv, q):
    """Tapered brush-strokes of golden light rising out of the ink — the words of Allah shown only as light (no letters).
    Brightest near the sea; faint where they pass behind the ayah text."""
    if ta < q['rib0']: return
    wl = waterline(ta, q)
    for r in STROKES:
        t0 = q['rib0'] + r['t']
        if ta < t0: continue
        g = ease(seg(ta, t0, t0 + 2.6))
        y0 = wl - 2 if wl > HORIZON + 30 else HORIZON + 2
        y1 = lerp(y0, r['top'], g)
        if y0 - y1 < 4: continue
        n = 24; pts = []
        for s in range(n + 1):
            u = s/n; y = lerp(y0, y1, u)
            pts.append((r['x'] + r['sway']*math.sin(u*math.pi*r['curl'] + r['ph'] + tv*0.35)*u, y))
        left, right = [], []
        for s, (x, y) in enumerate(pts):
            u = s/n
            px, py = pts[max(0, s - 1)]; nx, ny = pts[min(n, s + 1)]
            dx, dy = nx - px, ny - py; L = math.hypot(dx, dy) or 1
            wdt = r['w']*(math.sin(math.pi*min(1, u*1.05))**0.7)*(1 - 0.45*u) + 0.6
            left.append((x - dy/L*wdt, y + dx/L*wdt)); right.append((x + dy/L*wdt, y - dx/L*wdt))
        p = skia.Path(); p.moveTo(*left[0])
        for pt in left[1:]: p.lineTo(*pt)
        for pt in reversed(right): p.lineTo(*pt)
        p.close()
        ys = [y0, y0 - 0.35*(y0 - y1), y1]
        hi = clamp((y1 - 900)/140)*0.55 + 0.3          # fainter where it reaches behind the text
        shader = skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [C((90, 70, 120), 0.9), C(GOLD, 0.95), C((255, 236, 200), hi)], [0, 0.35, 1])
        cv.drawPath(p, glow(GOLD, 0.2*g, 12))
        cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=shader))
        tx, ty = pts[-1]
        cv.drawCircle(tx, ty, 4, fill((255, 250, 235), (0.9 if ty > 940 else 0.35)*g))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    brush_strokes(cv, ta, tv, q)
    d = seg(ta, q['drop'], q['ink0'])                  # the falling drop of ink
    if 0 < d < 1:
        y = lerp(620, DROP[1], d*d)
        cv.drawCircle(DROP[0], y, 10, fill((14, 12, 30), 1)); cv.drawCircle(DROP[0], y, 10, stroke(GOLD, 0.8, 2))
    sp = seg(ta, q['ink0'], q['ink0'] + 0.6)
    if 0 < sp < 1:
        for i in range(10):
            ang = math.pi + i*math.pi/9
            cv.drawCircle(DROP[0] + math.cos(ang)*50*sp, DROP[1] + math.sin(ang)*70*sp + 120*sp*sp, 4, fill((40, 30, 70), 1 - sp))
    p = dict(STAND, head=-4)
    p = blend(p, dict(STAND, head=0, ua1=70, fa1=78), window(ta, T[3] - 0.2, T[4] + 0.6, 0.3))
    p = blend(p, dict(STAND, head=-22, torso=-4), seg(ta, q['rib0'] + 0.3, q['rib0'] + 1.0))
    p = blend(p, dict(STAND, head=-26, torso=-6, ua1=40, fa1=60, ua2=34, fa2=54), seg(ta, q['awe'], q['awe'] + 1.0))
    if ta >= q['sj']:
        p = sujood_motion(ta, q['sj'], q['sj'] + 2.6, down=1.4, up=1.4, start=dict(STAND, head=-20))
        dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
        p = blend(p, dua, seg(ta, q['sj'] + 4.0, q['sj'] + 5.0))
    figure(cv, YOU, p, 1, P['main'], 1.0, s=SC*1.12, heart='light', heart_a=0.4 + 0.6*seg(ta, q['awe'], q['awe'] + 1.5), width=13, glow_r=12)

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('ماذا لو صار البحر', 74, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('كلّه حبرًا؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)
    ca = seg(ta, q['card'], q['card'] + 0.8)
    if ca > 0:
        y0, y1 = 1450, 1668
        panel = skia.RRect.MakeRectXY(skia.Rect(90, y0, W - 90, y1), 34, 34)
        cv.drawRRect(panel, fill((8, 12, 20), 0.88*ca))
        cv.drawRRect(panel, glow_stroke(P['teal'], 0.45*ca, 3, 8)); cv.drawRRect(panel, stroke(P['teal'], 0.75*ca, 2))
        draw_text_center(cv, text_image('اليوم الجمعة', 58, (230, 250, 244)), W/2, y0 + 58, ca)
        draw_text_center(cv, text_image('لا تنسَ قراءة سورة الكهف', 48, (225, 232, 240)), W/2, y0 + 128, ca)
        draw_text_center(cv, text_image('«أضاء له من النور ما بين الجمعتين»', 32, (150, 205, 192)), W/2, y0 + 190, ca*seg(ta, q['card'] + 0.5, q['card'] + 1.2))
