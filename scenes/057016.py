"""Al-Hadid 57:16 — ۞ أَلَمْ يَأْنِ لِلَّذِينَ ءَامَنُوٓا۟ أَن تَخْشَعَ قُلُوبُهُمْ لِذِكْرِ ٱللَّهِ وَمَا نَزَلَ مِنَ ٱلْحَقِّ … فَقَسَتْ قُلُوبُهُمْ ۖ وَكَثِيرٌ مِّنْهُمْ فَٰسِقُونَ
Concept: 2 am, the phone glowing in his hands, the Mushaf gathering dust on the shelf. The ayah calls him; a vision shows
people who left their Book until their hearts turned to stone; he puts the phone down, takes the Mushaf, blows off the dust
and opens it as Fajr breaks. End card: «بلى يا ربّ… قد آن» (al-Fudayl ibn ʿIyad's answer when he heard this ayah).
 hook (frame 1)          a big question over the scene: «متى آخر مرة فتحتَ المصحف؟»; he scrolls, the phone flickers bright.
 ألم يأن للذين آمنوا      a teal glimmer through the dust on the Mushaf; his heart is dim under a grey crust.
 أن تخشع قلوبهم         he stops scrolling and looks up at the shelf; his heart's crust cracks with light.
 لذكر الله وما نزل من الحق  the Mushaf glows; light drifts down onto it; he lays the phone face-down on the floor.
 ولا يكونوا كالذين أوتوا الكتاب من قبل  a grey vision on the left: people sitting by closed books.
 فطال عليهم الأمد        the clock spins, the window flickers day-night-day, dust and cobwebs cover them.
 فقست قلوبهم            their hearts turn to stone with a dull thud; their light goes out.
 وكثير منهم فاسقون       the vision fades into the dark. He gets up, takes the Mushaf, blows the dust away and kneels
                         with it open; the window turns to Fajr; his heart shines.
Words: 0 ۞ 1 ألم 2 يأن 3 للذين 4 آمنوا 5 أن 6 تخشع 7 قلوبهم 8 لذكر 9 الله 10 وما 11 نزل 12 من 13 الحق 14 ولا 15 يكونوا
       16 كالذين 17 أوتوا 18 الكتاب 19 من 20 قبل 21 فطال 22 عليهم 23 الأمد 24 فقست 25 قلوبهم 26 وكثير 27 منهم 28 فاسقون
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 5.6
END_CTA = 'أرسلها لصاحبك… قبل أن يطول الأمد'
SFX = [(25.0, 'sfx/boom.wav', 0.16)]

YOU_X, SHELF_X, SHELF_Y = 705, 470, FLOOR - 205
WIN = skia.Rect(842, FLOOR - 330, 1012, FLOOR - 110)
CLOCK = (250, FLOOR - 255)
OTHERS = [(95, 0.86), (190, 0.9), (285, 0.84)]
GREEN, GOLD = (34, 92, 74), (226, 190, 120)

def plan(T):
    return dict(call=T[1], heart=T[6], look=T[5], phone_down=T[11] + 0.4, vis0=T[14], lapse0=T[21], lapse1=T[24],
                stone=T[24], fade=T[26] + 0.4, up=T[27] + 0.3, take=T[28] + 0.4, blow=T[28] + 1.2, open=T[28] + 2.0,
                kneel=T[28] + 2.6, fajr0=T[28] + 1.5, card=T[28] + 4.6)

def fajr(ta, q): return ease(seg(ta, q['fajr0'], q['fajr0'] + 4.0))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = fajr(ta, q)
    # the room
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, FLOOR)], [C(lerp_c((10, 13, 22), (30, 30, 44), u)), C(lerp_c((18, 22, 34), (58, 50, 62), u))])))
    cv.drawRect(skia.Rect(0, FLOOR, W, H), fill(lerp_c((14, 12, 14), (40, 32, 30), u), 1))
    # window: night outside (time-lapse flicker during فطال عليهم الأمد) → Fajr
    lap = window(ta, q['lapse0'], q['lapse1'], 0.3)
    wu = max(u, lap*(0.5 + 0.5*math.sin((ta - q['lapse0'])*9)))
    cv.save(); cv.clipRect(WIN)
    dawn_sky(cv, tv, wu, sun_x=930, star_a=1.0); cv.restore()
    cv.drawRect(WIN, stroke((70, 64, 70), 1, 8)); cv.drawLine(WIN.centerX(), WIN.top(), WIN.centerX(), WIN.bottom(), stroke((70, 64, 70), 1, 5))
    cv.drawLine(WIN.left(), WIN.centerY(), WIN.right(), WIN.centerY(), stroke((70, 64, 70), 1, 5))
    if u > 0:   # Fajr light falling into the room
        p = skia.Path(); p.moveTo(WIN.left(), WIN.top()); p.lineTo(WIN.left(), WIN.bottom()); p.lineTo(WIN.left() - 420, FLOOR); p.lineTo(WIN.left() - 160, FLOOR); p.close()
        cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(WIN.left(), 0), (WIN.left() - 400, 0)], [C((255, 214, 170), 0.22*u), C((255, 214, 170), 0)])))
    # wall clock (spins during the long passing of time)
    cx, cy = CLOCK
    cv.drawCircle(cx, cy, 34, fill((40, 40, 52), 1)); cv.drawCircle(cx, cy, 34, stroke((110, 110, 130), 1, 3))
    spin = 60*seg(ta, q['lapse0'], q['lapse1'])**1.4
    for (L, base, rate, wdt) in ((24, 0.0, 1.0, 3), (17, 1.1, 1/12, 4)):
        ang = base + (spin*rate + 0.0)*2*math.pi + tv*0.02
        cv.drawLine(cx, cy, cx + L*math.sin(ang), cy - L*math.cos(ang), stroke((210, 210, 220), 1, wdt))

def lerp_c(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))

def mushaf(cv, x, y, open_u, a=1.0, dust=0.0, glow_a=0.0, tilt=0.0):
    """A Mushaf: closed (green cover, gold frame) → open pages. x, y = bottom centre. No writing is drawn."""
    if a <= 0.01: return
    cv.save(); cv.translate(x, y); cv.rotate(tilt)
    if glow_a > 0: cv.drawCircle(0, -30, 70 + 30*open_u, glow((236, 252, 244) if open_u < 0.5 else (255, 226, 180), 0.55*glow_a*a, 26))
    if open_u < 0.5:
        r = skia.Rect(-26, -62, 26, 0)
        cv.drawRect(r, fill(GREEN, a)); cv.drawRect(skia.Rect(-21, -57, 21, -5), stroke(GOLD, a, 2.2))
        cv.drawCircle(0, -31, 8, stroke(GOLD, a, 2))
        if dust > 0: cv.drawRect(r, fill((120, 116, 108), 0.55*dust*a))
    else:
        o = ease(seg(open_u, 0.5, 1.0))
        for sgn in (-1, 1):
            p = skia.Path(); p.moveTo(0, -4); p.quadTo(sgn*30*o, -14, sgn*58*o, -6); p.lineTo(sgn*58*o, -58); p.quadTo(sgn*30*o, -64, 0, -54); p.close()
            cv.drawPath(p, fill((246, 236, 212), a)); cv.drawPath(p, stroke(GOLD, a, 2))
        cv.drawRect(skia.Rect(-62*o, -6, 62*o, 0), fill(GREEN, a))
    cv.restore()

def stone_heart(cv, x, y, s, a):
    p = skia.Path(); rnd = random.Random(int(x))
    for k in range(8):
        ang = k*math.pi/4; r = 9*s*rnd.uniform(0.8, 1.15)
        (p.moveTo if k == 0 else p.lineTo)(x + math.cos(ang)*r, y + math.sin(ang)*r)
    p.close()
    cv.drawPath(p, fill((92, 92, 98), a)); cv.drawPath(p, stroke((60, 60, 66), a, 1.5))

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = fajr(ta, q)
    # camera: close on the glowing phone → the shelf and him → wide enough for the vision → close on the Mushaf
    z, cx = 1.7, YOU_X - 40
    for (t0, t1, z1, c1) in ((q['look'] - 0.3, q['look'] + 1.6, 1.35, 575), (q['vis0'] - 0.2, q['vis0'] + 1.4, 1.26, 425),
                             (q['up'], q['up'] + 1.0, 1.04, SHELF_X + 90),            # standing: pull back so his head stays below the text
                             (q['kneel'], q['kneel'] + 1.6, 1.38, SHELF_X + 70)):
        vv = ease(seg(ta, t0, t1)); z, cx = lerp(z, z1, vv), lerp(cx, c1, vv)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)
    cv.drawRect(skia.Rect(SHELF_X - 80, SHELF_Y, SHELF_X + 80, SHELF_Y + 10), fill((86, 64, 48), 1))   # the shelf

    # ---- the vision: people who left their Book until their hearts hardened ----
    va = seg(ta, q['vis0'], q['vis0'] + 1.2) * (1 - seg(ta, q['fade'], q['fade'] + 1.6))
    lap = seg(ta, q['lapse0'], q['lapse1'])
    st = seg(ta, q['stone'], q['stone'] + 0.5)
    if va > 0:
        for i, (ox, sc) in enumerate(OTHERS):
            col = lerp_c((150, 156, 170), (96, 98, 106), st)
            p = dict(SIT, torso=6 + 10*lap, head=18 + 10*lap, ua1=30, fa1=40, ua2=22, fa2=34)
            J = figure(cv, ox, p, 1, col, 0.62*va, s=SC*sc, heart=None, width=10, glow_r=3)
            mushaf(cv, ox + 58*sc, FLOOR, 0.0, 0.7*va, dust=0.4 + 0.6*lap)
            hx, hy = J['heart']
            if st < 1: cv.drawCircle(hx, hy, 6*sc, glow(P['teal'], 0.5*va*(1 - st)*(1 - 0.6*lap), 6))
            if st > 0:
                stone_heart(cv, hx, hy, sc*(0.6 + 0.6*st), va*st)
            if lap > 0:   # dust settling on them
                rnd = random.Random(30 + i)
                for d in range(int(16*lap)):
                    cv.drawCircle(ox + rnd.uniform(-40, 60), FLOOR - rnd.uniform(10, 170*sc), 1.8, fill((150, 146, 136), 0.6*va))
        if lap > 0:       # cobwebs creeping from the corner
            web = skia.Path(); R = 260*lap
            for kk in range(6):
                ang = math.radians(10 + kk*14); web.moveTo(0, FLOOR - 330); web.lineTo(math.cos(ang)*R, FLOOR - 330 + math.sin(ang)*R)
            for rr in (0.35, 0.6, 0.85):
                web.moveTo(R*rr, FLOOR - 330)
                for kk in range(1, 6):
                    ang = math.radians(10 + kk*14); web.lineTo(math.cos(ang)*R*rr, FLOOR - 330 + math.sin(ang)*R*rr)
            cv.drawPath(web, stroke((170, 170, 178), 0.35*va, 1.4))

    # ---- the Mushaf on the shelf (then in his hands) ----
    dust = 1 - ease(seg(ta, q['blow'], q['blow'] + 0.5))
    call = max(window(ta, q['call'], q['call'] + 1.6, 0.4)*0.6, ease(seg(ta, T[8], T[9] + 0.6)))
    taken = ta >= q['take']

    # ---- "you" ----
    phone_a = 1 - seg(ta, q['phone_down'], q['phone_down'] + 0.6)
    scroll = 6*math.sin(tv*11)*(1 - seg(ta, q['look'], q['look'] + 0.4))
    p = dict(SIT, torso=14, head=26, ua1=34, fa1=118 + scroll, ua2=26, fa2=112)
    p = blend(p, dict(SIT, torso=4, head=-14, ua1=30, fa1=110, ua2=22, fa2=104), seg(ta, q['look'], q['look'] + 0.8))      # looks up at the shelf
    p = blend(p, dict(SIT, torso=10, head=8, ua1=40, fa1=20, ua2=30, fa2=16), seg(ta, q['phone_down'] - 0.2, q['phone_down'] + 0.6))  # lays the phone down
    p = blend(p, dict(SIT, torso=4, head=-4, ua1=24, fa1=30, ua2=18, fa2=24), seg(ta, q['vis0'] + 0.4, q['vis0'] + 1.2))          # turns to the vision
    x, face = YOU_X, -1.0
    if ta >= q['up']:
        x = walk_x(ta, q['up'] + 0.7, q['take'] - 0.1, YOU_X, SHELF_X + 85)
        p = blend(p, CROUCH, seg(ta, q['up'], q['up'] + 0.4)); p = blend(p, STAND, seg(ta, q['up'] + 0.35, q['up'] + 0.75))
        if ta > q['up'] + 0.7: p = blend(STAND, walk(x*0.034), seg(ta, q['up'] + 0.7, q['up'] + 0.9)*(1 - seg(ta, q['take'] - 0.3, q['take'] - 0.05)))
        p = blend(p, dict(STAND, head=-20, ua1=150, fa1=160), window(ta, q['take'] - 0.25, q['take'] + 0.5, 0.25))             # reaches up for it
        p = blend(p, dict(STAND, head=14, torso=8, ua1=40, fa1=80, ua2=34, fa2=74), seg(ta, q['take'] + 0.4, q['take'] + 0.8))    # holds it, blows the dust
        face = lerp(-1.0, 1.0, ease(seg(ta, q['open'] - 0.2, q['open'] + 0.4)))                                                 # turns to the window
        p = blend(p, dict(KNEEL_REST, head=12, torso=10, ua1=44, fa1=80, ua2=38, fa2=74), seg(ta, q['kneel'], q['kneel'] + 1.0))
    crust = 1 - seg(ta, q['heart'], q['heart'] + 1.4)
    ha = 0.3 + 0.35*(1 - crust) + 0.35*seg(ta, q['open'], q['open'] + 1.0)
    J = figure(cv, x, p, face, P['main'], 1.0, heart='light', heart_a=ha, width=12, glow_r=11)
    hx, hy = J['heart']
    if crust > 0.02:      # a grey crust over his heart that cracks at تخشع
        cv.drawCircle(hx, hy, 11, stroke((110, 110, 118), 0.9*crust, 4))
        if crust < 1:
            for kk in range(5):
                ang = kk*1.26 + 0.4
                cv.drawLine(hx, hy, hx + math.cos(ang)*16*(1 - crust), hy + math.sin(ang)*16*(1 - crust), stroke((225, 252, 244), 0.9*crust, 1.6))
    # phone: in his hands, then face-down on the floor
    if phone_a > 0.01:
        h1 = J['hands'][0]
        phone_glow(cv, tv, h1[0] - 6, h1[1] - 14, a=phone_a, s=0.26)
        if ta < q['look']:
            rnd = random.Random(int(tv*6))
            for kk in range(3):
                cv.drawCircle(h1[0] + rnd.uniform(-30, 30), h1[1] - 40 - rnd.uniform(0, 70), 2.2, fill((255, 190, 140), 0.7))
    if ta >= q['phone_down']:
        cv.drawRect(skia.Rect(YOU_X - 96, FLOOR - 5, YOU_X - 64, FLOOR), fill((30, 28, 36), 1))
    # the Mushaf: on the shelf → in his hands
    if not taken:
        mushaf(cv, SHELF_X, SHELF_Y, 0.0, 1.0, dust=dust, glow_a=call)
        if call > 0:     # light drifting down onto it (وما نزل من الحق) and a soft beam to him
            dl = seg(ta, T[10], T[13] + 1.0)*(1 - seg(ta, T[14], T[14] + 1.0))
            for kk in range(14):
                uu = (tv*0.35 + kk/14) % 1
                cv.drawCircle(SHELF_X + 40*math.sin(kk*2.1), lerp(SHELF_Y - 380, SHELF_Y - 40, uu), 2.4, fill((236, 252, 244), 0.8*dl*math.sin(math.pi*uu)))
    else:
        h1, h2 = J['hands']; bx, by = (h1[0] + h2[0])/2, (h1[1] + h2[1])/2 + 4
        op = seg(ta, q['open'], q['open'] + 0.8)
        mushaf(cv, bx, by + 30, op, 1.0, dust=dust, glow_a=0.4 + 0.6*op)
        b = seg(ta, q['blow'], q['blow'] + 0.9)
        if 0 < b < 1:    # dust blown off
            rnd = random.Random(8)
            for kk in range(26):
                ang = rnd.uniform(-1.2, 1.2) + (math.pi if face < 0 else 0); d = 140*ease(b)*rnd.uniform(0.4, 1)
                cv.drawCircle(bx + math.cos(ang)*d, by - 10 + math.sin(ang)*d*0.5 - 30*b, 2.4, fill((170, 164, 150), 0.8*(1 - b)))
        if op > 0: cv.drawCircle(J['head'][0], J['head'][1], 60, glow((255, 226, 180), 0.3*op, 30))   # its light on his face
    cv.restore()

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    # hook question (not Quran text — set in the UI font, not the Mushaf font)
    hk = 1 - seg(tv, 2.0, 2.8)
    if hk > 0:
        draw_text_center(cv, text_image('متى آخر مرة', 74, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('فتحتَ المصحف؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)
    ca = seg(ta, q['card'], q['card'] + 0.8)
    if ca > 0:
        y0, y1 = 1450, 1610
        panel = skia.RRect.MakeRectXY(skia.Rect(150, y0, W - 150, y1), 34, 34)
        cv.drawRRect(panel, fill((8, 12, 20), 0.85*ca))
        cv.drawRRect(panel, glow_stroke(P['teal'], 0.45*ca, 3, 8)); cv.drawRRect(panel, stroke(P['teal'], 0.75*ca, 2))
        draw_text_center(cv, text_image('بلى يا ربّ… قد آن', 62, (236, 252, 244)), W/2, y0 + 62, ca)
        draw_text_center(cv, text_image('يُروى عن الفضيل بن عياض حين سمعها', 32, (150, 205, 192)), W/2, y0 + 126, ca*seg(ta, q['card'] + 0.5, q['card'] + 1.1))
