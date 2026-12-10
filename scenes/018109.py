"""Al-Kahf 18:109 (Friday reel) — قُل لَّوْ كَانَ ٱلْبَحْرُ مِدَادًا لِّكَلِمَٰتِ رَبِّى لَنَفِدَ ٱلْبَحْرُ قَبْلَ أَن تَنفَدَ كَلِمَٰتُ رَبِّى وَلَوْ جِئْنَا بِمِثْلِهِۦ مَدَدًا
Concept: the whole sea turns to ink; endless ribbons of light rise out of it across the sky; the sea runs dry — the light
never stops; a second sea pours in and runs dry too. The words of Allah are shown only as abstract light (no letters).
 hook (frame 1)   «ماذا لو صار البحر كلّه حبرًا؟» over a bright sunrise sea; "you" on the beach, waves rolling in.
 لو كان البحر     the sun glitters on the sea; he looks out at it.
 مدادا            the sea turns to deep ink with gold flecks, sweeping from the horizon to the shore.
 لكلمات ربي       ribbons of golden light rise out of the ink and flow across the sky, more and more.
 لنفد البحر       the waterline pulls back towards the horizon; the sea drains, the wet seabed shows.
 قبل أن تنفد كلمات ربي  the sea is dry — yet the ribbons keep coming, filling the sky; he looks up in awe.
 ولو جئنا بمثله مددا  a second sea of ink rushes in from the horizon, and drains into the light as well;
                  on «مددا» he goes down into sujood, then kneels in du'a.
 ending           Jum'ah card: «اليوم الجمعة… لا تنسَ قراءة سورة الكهف» + «أضاء له من النور ما بين الجمعتين».
Words: 0 قل 1 لو 2 كان 3 البحر 4 مدادا 5 لكلمات 6 ربي 7 لنفد 8 البحر 9 قبل 10 أن 11 تنفد 12 كلمات 13 ربي 14 ولو 15 جئنا 16 بمثله 17 مددا
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 6.2
END_CTA = 'أرسلها لمن تحب… واقرأ الكهف اليوم'

HORIZON = 1130
SHORE_X = 330            # the beach ends here; the sea lies to the right
YOU = 175
SEA = (40, 120, 150); SEA_HI = (120, 200, 210)
INK = (14, 16, 40); INK_HI = (230, 190, 110)
SAND = (150, 126, 96); WET = (86, 72, 62)
GOLD = (255, 214, 150)

def plan(T):
    return dict(ink0=T[4] - 0.2, ink1=T[5] + 0.3, rib0=T[5], drain0=T[7], drain1=T[9] + 0.4, awe=T[9],
                refill0=T[15] - 0.2, refill1=T[16] + 0.2, drain2=T[16] + 0.4, sj=T[17] + 0.2, card=T[17] + 3.4)

def waterline(ta, q):
    """y of the water's near edge: FLOOR = full sea, HORIZON = dry."""
    d1 = ease(seg(ta, q['drain0'], q['drain1']))
    y = lerp(FLOOR, HORIZON + 4, d1)
    r = ease(seg(ta, q['refill0'], q['refill1']))
    y = lerp(y, FLOOR, r)
    d2 = ease(seg(ta, q['drain2'], q['drain2'] + 5.0))
    return lerp(y, lerp(FLOOR, HORIZON + 60, 0.75), d2) if ta > q['drain2'] else y

def ink_u(ta, q): return ease(seg(ta, q['ink0'], q['ink1']))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    dawn_sky(cv, tv, 1.0, sun_x=860, star_a=0.0)
    iu = ink_u(ta, q); wl = waterline(ta, q)
    # seabed (shows as the sea drains)
    bed = skia.Path(); bed.moveTo(SHORE_X - 60, FLOOR); bed.lineTo(SHORE_X + 40, HORIZON); bed.lineTo(W + 10, HORIZON); bed.lineTo(W + 10, FLOOR); bed.close()
    cv.drawPath(bed, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, FLOOR)], [C((110, 92, 82)), C(WET)])))
    rnd = random.Random(5)
    for i in range(26):          # cracks in the dry seabed
        x = rnd.uniform(SHORE_X + 60, W); y = rnd.uniform(HORIZON + 20, FLOOR - 6)
        if y < wl - 6:
            cv.drawLine(x, y, x + rnd.uniform(-30, 30), y + rnd.uniform(-6, 6), stroke((70, 58, 52), 0.8, 1.4))
    # the sea: from the horizon down to the waterline
    if wl > HORIZON + 2:
        sea = skia.Path(); sea.moveTo(SHORE_X + 40 - (SHORE_X + 40 - (SHORE_X - 60))*((wl - HORIZON)/(FLOOR - HORIZON)), wl)
        sea.lineTo(SHORE_X + 40, HORIZON); sea.lineTo(W + 10, HORIZON); sea.lineTo(W + 10, wl); sea.close()
        top_c = tuple(lerp(a, b, iu) for a, b in zip((120, 170, 200), (30, 30, 70)))
        bot_c = tuple(lerp(a, b, iu) for a, b in zip(SEA, INK))
        cv.drawPath(sea, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, max(wl, HORIZON + 10))], [C(top_c), C(bot_c)])))
        # glitter / ink flecks and rolling wave lines
        cv.save(); cv.clipPath(sea, skia.ClipOp.kIntersect, True)
        for i in range(70):
            x = (rnd.uniform(0, W) + tv*20*(1 if i % 2 else -1)) % W
            y = HORIZON + ((i*37) % int(max(10, wl - HORIZON)))
            col = tuple(lerp(a, b, iu) for a, b in zip((255, 240, 200), INK_HI))
            L = 6 + 14*(y - HORIZON)/(FLOOR - HORIZON)
            cv.drawLine(x, y, x + L, y, stroke(col, 0.55*(0.6 + 0.4*math.sin(tv*3 + i)), 2))
        for j in range(4):
            yy = HORIZON + (j + 1)*(wl - HORIZON)/5 + 6*math.sin(tv*1.2 + j)
            p = skia.Path(); p.moveTo(SHORE_X - 80, yy)
            for x in range(SHORE_X - 80, W + 20, 30): p.lineTo(x, yy + 5*math.sin(x*0.02 + tv*2 + j))
            cv.drawPath(p, stroke(tuple(lerp(a, b, iu) for a, b in zip(SEA_HI, (60, 60, 110))), 0.35, 2))
        cv.restore()
        # the sweep of ink from the horizon to the shore
        if 0 < iu < 1:
            yb = lerp(HORIZON, FLOOR, iu)
            cv.drawLine(SHORE_X - 80, yb, W, yb, glow_stroke(INK_HI, 0.5*(1 - abs(iu - 0.5)*2), 4, 10))
        # the second sea rushing in from the horizon
        rf = seg(ta, q['refill0'], q['refill1'])
        if 0 < rf < 1:
            yb = lerp(HORIZON, FLOOR, ease(rf))
            cv.drawLine(SHORE_X - 80, yb, W, yb, glow_stroke((255, 236, 200), 0.7*(1 - rf), 6, 12))
    # the beach on the left
    beach = skia.Path(); beach.moveTo(-10, HORIZON + 30); beach.cubicTo(120, HORIZON + 10, 260, HORIZON + 40, SHORE_X + 40, HORIZON)
    beach.lineTo(SHORE_X - 60, FLOOR + 2); beach.lineTo(-10, FLOOR + 2); beach.close()
    cv.drawPath(beach, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, HORIZON), (0, FLOOR)], [C((196, 166, 126)), C(SAND)])))
    # foam where the sea meets the beach (only while the sea is there)
    if wl > FLOOR - 30:
        for i in range(5):
            u = (tv*0.35 + i/5) % 1
            cv.drawLine(SHORE_X - 60 + 30*u, FLOOR - 4 - 40*u, SHORE_X + 30 + 70*u, FLOOR - 6 - 44*u, stroke((240, 246, 250), 0.5*math.sin(math.pi*u), 3))

RIBBONS = []
_r = random.Random(11)
for i in range(46):
    RIBBONS.append(dict(t=i*0.33 + _r.uniform(0, 0.25), x=_r.uniform(SHORE_X + 90, W - 40), top=_r.uniform(0.0, 0.85),
                        sway=_r.uniform(60, 180)*(1 if i % 2 else -1), ph=_r.uniform(0, 6), w=_r.uniform(2.0, 3.6)))

FADE_TOP, FADE_FULL = 860, 1010      # ribbons fade out before they reach the ayah text

def ribbons(cv, ta, tv, q):
    """Endless ribbons of golden light rising out of the ink — the words of Allah shown only as light, no letters."""
    if ta < q['rib0']: return
    wl = waterline(ta, q)
    for i, r in enumerate(RIBBONS):
        t0 = q['rib0'] + r['t']
        if ta < t0: continue
        g = ease(seg(ta, t0, t0 + 2.2))
        y0 = wl if ta < q['drain1'] or ta > q['refill0'] else HORIZON + 8      # once the sea is dry they rise from the horizon itself
        top = lerp(780, HORIZON - 70, r['top'])
        x0 = r['x']; y1 = lerp(y0, top, g)
        steps = 18; a = 0.75*(0.6 + 0.4*math.sin(tv*1.5 + r['ph'])); prev = (x0, y0)
        for s_ in range(1, steps + 1):
            u = s_/steps
            y = lerp(y0, y1, u); x = x0 + r['sway']*math.sin(u*math.pi*1.2 + r['ph'] + tv*0.4)*u
            fa = a*clamp((y - FADE_TOP)/(FADE_FULL - FADE_TOP))
            if fa > 0.01:
                cv.drawLine(prev[0], prev[1], x, y, glow_stroke(GOLD, 0.35*fa, r['w'] + 3, 8)); cv.drawLine(prev[0], prev[1], x, y, stroke((255, 240, 210), fa, r['w']))
            prev = (x, y)
        # the bright 'pen tip' still writing at the top of each ribbon
        tx = x0 + r['sway']*math.sin(math.pi*1.2 + r['ph'] + tv*0.4)
        cv.drawCircle(tx, y1, 3.5, fill((255, 250, 235), 0.9*g*clamp((y1 - FADE_TOP)/(FADE_FULL - FADE_TOP))))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    ribbons(cv, ta, tv, q)
    # "you" on the beach
    p = dict(STAND, head=-4)
    p = blend(p, dict(STAND, head=0, ua1=70, fa1=78), window(ta, T[3] - 0.2, T[4] + 0.6, 0.3))            # gestures at the sea
    p = blend(p, dict(STAND, head=-22, torso=-4), seg(ta, q['rib0'] + 0.3, q['rib0'] + 1.0))             # looks up at the light
    p = blend(p, dict(STAND, head=-26, torso=-6, ua1=40, fa1=60, ua2=34, fa2=54), seg(ta, q['awe'], q['awe'] + 1.0))   # open hands, awe
    if ta >= q['sj']:
        p = sujood_motion(ta, q['sj'], q['sj'] + 2.6, down=1.4, up=1.4, start=dict(STAND, head=-20))
        dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
        p = blend(p, dua, seg(ta, q['sj'] + 4.0, q['sj'] + 5.0))
    figure(cv, YOU, p, 1, P['main'], 1.0, heart='light', heart_a=0.4 + 0.6*seg(ta, q['awe'], q['awe'] + 1.5), width=12, glow_r=11)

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
