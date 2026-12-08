"""Al-Isra 17:23–24 — وَقَضَىٰ رَبُّكَ أَلَّا تَعْبُدُوٓا۟ إِلَّآ إِيَّاهُ وَبِٱلْوَٰلِدَيْنِ إِحْسَٰنًا … وَقُل رَّبِّ ٱرْحَمْهُمَا كَمَا رَبَّيَانِى صَغِيرًا
Concept: a whole life in one reel — the parents raise the child; he grows up as they grow old; he is tempted to say
"uff" and holds it back, speaks kindly, lowers a wing of mercy over them and prays for them as they once carried him.
 frame 1 · ۞ وقضى ربك   bright morning, close: a toddler takes his first steps from his father to his mother's open arms.
 ألا تعبدوا إلا إياه      father goes into sujood, the little one copies him beside him; mother in du'a.
 وبالوالدين إحسانا        the child walks on and grows into a young man while his parents start to stoop; light links their hearts.
 إما يبلغن عندك الكبر …    old age: the father leans on a cane (أحدهما), then the mother stoops too (كلاهما); evening; leaves fall.
                         the son is busy with his phone.
 فلا تقل لهما أف          the cane slips and falls; a red spark of «uff» forms at his mouth — he holds it back and it fades.
 ولا تنهرهما              a harsh red jag starts — fades; he puts the phone away, walks over, picks up the cane and gives it back.
 وقل لهما قولا كريما      soft light flows from him to them; their hearts brighten, the mother lifts her head.
 واخفض لهما جناح الذل من الرحمة  he kneels before them; a wing of light unfolds from his shoulder and lowers around them;
                         the evening turns golden.
 وقل رب ارحمهما كما ربياني صغيرا  hands raised in du'a; a golden memory appears: young parents swinging their small child
                         between them; on «صغيرا» the little one glows.
Words: 0 ۞ 1 وقضى 2 ربك 3 ألا 4 تعبدوا 5 إلا 6 إياه 7 وبالوالدين 8 إحسانا 9 إما 10 يبلغن 11 عندك 12 الكبر 13 أحدهما 14 أو
       15 كلاهما 16 فلا 17 تقل 18 لهما 19 أف 20 ولا 21 تنهرهما 22 وقل 23 لهما 24 قولا 25 كريما 26 ۝ |
       27 واخفض 28 لهما 29 جناح 30 الذل 31 من 32 الرحمة 33 وقل 34 رب 35 ارحمهما 36 كما 37 ربياني 38 صغيرا 39 ۝
"""
import math, random
from reelkit.kit import *

LEAD_IN = 0.7
FADE_IN = 0
TAIL = 4.6
AYAH_JOIN = (0.30, 0.08)
END_CTA = 'أرسلها لإخوتك… وادعُ لوالديك: ربِّ ارحمهما'

FX0, FX, MX = 445, 345, 205          # father (opening / later); mother on the left
CX0, CX_SJ, CX1 = 282, 575, 665      # the child: first steps from his mother → his sujood place → adult place
PAR = (196, 210, 226)                # parents' colour
RED = (220, 90, 70)
GOLD = (250, 214, 150)

def plan(T):
    return dict(sj=T[4] + 0.1, sj_up=T[6] + 0.3, grow0=T[7] + 0.3, grow1=T[9] - 0.2, cane=T[10], one=T[13], both=T[15],
                phone=T[11], drop=T[16] + 0.1, uff0=T[17] + 0.3, uff1=T[19] + 0.15, jag=T[21], go=T[21] + 0.9,
                pick=T[22] - 0.2, give=T[22] + 0.6, kind=T[24] - 0.6, kneel=T[27] - 0.1, wing=T[29], wing_dn=T[30],
                gold=T[32], dua=T[33] + 0.2, mem=T[36] - 0.3, small=T[38])

def sky_u(ta, q):
    u = lerp(0.95, 0.42, ease(seg(ta, q['grow0'], q['both'] + 1.5)))
    return lerp(u, 1.0, ease(seg(ta, q['wing_dn'], q['gold'] + 2.0)))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = sky_u(ta, q)
    dawn_sky(cv, tv, u, sun_x=880, star_a=0.0)
    hills(cv, u)
    near_slopes(cv, u, left=150, right=1000, h=110)
    lv = window(ta, q['cane'], q['drop'] + 4, 1.5)                   # autumn leaves while they grow old
    if lv > 0:
        rnd = random.Random(4)
        for i in range(22):
            x = (rnd.uniform(0, W) - tv*30*rnd.uniform(0.5, 1.5)) % (W + 100) - 50
            y = (rnd.uniform(0, FLOOR) + tv*rnd.uniform(40, 80)) % (FLOOR - 600) + 600
            cv.drawCircle(x + 10*math.sin(tv*2 + i), y, 4, fill((214, 142, 70), 0.75*lv))

def scarf(cv, J, a=1.0, col=(214, 224, 236)):
    """Mother's headscarf: a soft hood around the head, draped to the shoulders."""
    if a <= 0.01: return
    s = J['s']; hx, hy = J['head']; sx, sy = J['sh']
    p = skia.Path(); r = HR*s*1.32
    p.addCircle(hx, hy, r)
    d = skia.Path(); d.moveTo(hx - r*0.95, hy + r*0.2); d.quadTo(sx - r*1.1, sy - 4*s, sx - r*0.9, sy + 14*s)
    d.lineTo(sx + r*0.9, sy + 14*s); d.quadTo(sx + r*1.1, sy - 4*s, hx + r*0.95, hy + r*0.2); d.close()
    p = skia.Op(p, d, skia.PathOp.kUnion_PathOp) or p
    cv.drawPath(p, fill(col, 0.9*a))
    cv.drawCircle(hx, hy, HR*s*0.9, fill(PAR, a))                       # face

def cane_line(cv, J, face, a=1.0, fall=0.0):
    hx, hy = J['hands'][0]
    if fall <= 0:
        cv.drawLine(hx, hy - 6, hx + 14*face, FLOOR, stroke((150, 116, 84), a, 6)); return
    # slips out of the hand and falls flat forward
    ang = lerp(0.12, 1.45, ease(fall))*face
    x0 = hx + 14*face; L = FLOOR - hy + 6
    cv.drawLine(x0, FLOOR, x0 + math.sin(ang)*L, FLOOR - math.cos(ang)*L, stroke((150, 116, 84), a, 6))

def uff_spark(cv, x, y, g, a):
    """A small red burst at the mouth (the word «أف»)."""
    if a <= 0.01 or g <= 0.01: return
    p = skia.Path()
    for k in range(10):
        r = (18 if k % 2 else 7)*g; ang = k*math.pi/5
        (p.moveTo if k == 0 else p.lineTo)(x + math.cos(ang)*r, y + math.sin(ang)*r)
    p.close()
    cv.drawPath(p, glow(RED, 0.7*a, 8)); cv.drawPath(p, fill((255, 120, 96), a))

def jag(cv, x, y, face, g, a):
    if a <= 0.01 or g <= 0.01: return
    p = skia.Path(); p.moveTo(x, y)
    for k in range(1, 7):
        p.lineTo(x - face*k*22*g, y + (14 if k % 2 else -14)*g)
    cv.drawPath(p, glow_stroke(RED, 0.7*a, 6, 8)); cv.drawPath(p, stroke((255, 130, 100), a, 3))

def wing(cv, root, span, lower, unfold, a, tv):
    """A wing of light from his shoulder, reaching left over his parents.
    unfold 0→1 opens it; lower 0→1 brings it down from raised to wrapped around them."""
    if a <= 0.01 or unfold <= 0.01: return
    L = span*ease(unfold)
    p = skia.Path(); p.moveTo(0, 0)
    p.cubicTo(-0.25*L, -0.42*L, -0.72*L, -0.42*L, -L, -0.16*L)           # leading edge to the tip
    n = 6
    for i in range(n):                                                    # scalloped flight feathers back to the root
        x0 = -L + i*(L/n); x1 = -L + (i + 1)*(L/n)
        y0 = lerp(-0.16*L, 0.02*L, i/n); y1 = lerp(-0.16*L, 0.02*L, (i + 1)/n)
        p.quadTo((x0 + x1)/2, max(y0, y1) + 0.16*L*(1 - 0.5*i/n), x1, y1)
    p.close()
    cv.save(); cv.translate(*root); cv.rotate(lerp(40, 4, ease(lower)))
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (-L, 0)], [C((255, 236, 196), 0.42*a), C(GOLD, 0.16*a)])))
    cv.drawPath(p, glow_stroke(GOLD, 0.5*a, 6, 10)); cv.drawPath(p, stroke((255, 240, 210), 0.85*a, 2.4))
    for i in range(1, n):                                                 # feather lines
        x = -L + i*(L/n); y = lerp(-0.16*L, 0.02*L, i/n)
        q = skia.Path(); q.moveTo(-0.12*L, -0.05*L); q.quadTo(x*0.6, y - 0.12*L, x, y + 0.08*L)
        cv.drawPath(q, stroke((255, 240, 210), 0.45*a, 1.6))
    for i in range(5):
        u = (tv*0.35 + i*0.2) % 1
        cv.drawCircle(-L*u, -0.2*L*math.sin(math.pi*u), 2.6, fill((255, 248, 230), 0.8*a*math.sin(math.pi*u)))
    cv.restore()

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    # camera: a little close in the opening, then the full stage
    v = ease(seg(ta, 0.4, 3.0)); z = lerp(1.12, 1.0, v); cx = lerp(430, W/2, v)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)

    # ---- the son: toddler → young man → kneeling in du'a ----
    g = ease(seg(ta, q['grow0'], q['grow1']))                          # growing up
    s_child = SC*lerp(0.5, 1.0, g)
    if ta < q['sj'] - 0.6:                                              # first steps to his mother
        x = walk_x(ta, -0.7, 2.6, CX0, FX0 - 42)
        p = blend(walk(x*0.06), dict(STAND, ua1=60, fa1=80, ua2=50, fa2=70), seg(ta, 2.4, 2.9))
        face = 1.0
    elif ta < q['grow0']:                                               # sujood beside his father (copying him, a beat late)
        x = walk_x(ta, q['sj'] - 0.6, q['sj'] + 0.3, FX0 - 42, CX_SJ)
        face = 1.0
        p = walk(x*0.06) if ta < q['sj'] + 0.3 else sujood_motion(ta, q['sj'] + 0.45, q['sj_up'] + 0.2, down=1.4, up=1.2, start=STAND)
        p = blend(p, STAND, seg(ta, q['sj_up'] + 1.4, q['grow0']))
    else:
        x = walk_x(ta, q['grow0'], q['grow1'], CX_SJ, CX1)
        face = 1.0 if ta < q['grow1'] - 0.2 else lerp(1.0, -1.0, ease(seg(ta, q['grow1'] - 0.2, q['grow1'] + 0.5)))
        p = walk(x*0.034) if ta < q['grow1'] else STAND
    # busy with the phone, then «uff» / harsh word held back, then he goes to help
    phone = window(ta, q['phone'], q['go'] + 0.3, 0.6)
    if ta >= q['grow1']:
        p = blend(p, dict(STAND, head=26, ua1=24, fa1=118, ua2=-6, fa2=-2), phone)
        p = blend(p, dict(STAND, head=-2, ua1=24, fa1=118), seg(ta, q['drop'] + 0.3, q['drop'] + 0.8))     # looks up
        p = blend(p, dict(STAND, head=4, ua1=40, fa1=160, ua2=-6, fa2=-2), window(ta, q['uff1'] - 0.3, q['jag'] + 1.2, 0.3))   # hand over mouth
        if ta >= q['go']:
            x = walk_x(ta, q['go'], q['pick'], CX1, FX + 175)
            p = blend(STAND, walk(x*0.034), seg(ta, q['go'], q['go'] + 0.3)*(1 - seg(ta, q['pick'] - 0.3, q['pick'])))
            p = blend(p, dict(CROUCH, torso=40, ua1=70, fa1=60), window(ta, q['pick'], q['give'], 0.35))    # picks up the cane
            p = blend(p, dict(STAND, torso=6, ua1=70, fa1=78), window(ta, q['give'], q['give'] + 1.6, 0.4))   # hands it back
        if ta >= q['kind']:                                              # steps back a little, then kneels before them
            x = walk_x(ta, q['kind'], q['kind'] + 1.2, FX + 175, 600)
            p = blend(STAND, dict(STAND, head=8, ua1=30, fa1=60), seg(ta, q['kind'] + 1.2, q['kind'] + 1.8))
            p = blend(p, CROUCH, seg(ta, q['kneel'], q['kneel'] + 0.6))
            p = blend(p, dict(KNEEL_REST, head=22, torso=10), seg(ta, q['kneel'] + 0.5, q['kneel'] + 1.3))
            dua = dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6))
            p = blend(p, dua, seg(ta, q['dua'], q['dua'] + 1.0))
            face = -1.0
    J = figure(cv, x, p, face, P['main'], 1.0, s=s_child, heart='light', heart_a=0.5 + 0.5*seg(ta, q['kind'], q['kind'] + 1), width=12, glow_r=11)
    if phone > 0:
        hx, hy = J['hands'][0]
        phone_glow(cv, tv, hx - 6*face, hy - 18, a=phone*(1 - seg(ta, q['go'] - 0.2, q['go'] + 0.4)), s=0.28)
    hx, hy = J['head']; mx_ = hx + face*HR*s_child*0.9; my_ = hy + HR*s_child*0.35
    ug = ease(seg(ta, q['uff0'], q['uff1'])) * (1 - ease(seg(ta, q['uff1'] + 0.15, q['uff1'] + 0.9)))
    uff_spark(cv, mx_ + face*14*ug, my_, ug, 1.0)
    jg = ease(seg(ta, q['jag'], q['jag'] + 0.6)) * (1 - ease(seg(ta, q['jag'] + 0.6, q['jag'] + 1.3)))
    jag(cv, mx_ + face*10, my_ + 6, -face, jg, 1.0)
    # kind words: soft light from him to them
    kw = window(ta, q['kind'] - 0.4, q['kneel'], 0.5)
    if kw > 0:
        for i in range(10):
            u = ((tv*0.45 + i*0.1) % 1)
            px = lerp(mx_, (FX + MX)/2 + 20, u); py = lerp(my_, FLOOR - 230, u) - 40*math.sin(math.pi*u)
            cv.drawCircle(px, py, 3.2, fill((236, 252, 246), 0.85*kw*math.sin(math.pi*u)))
            if i % 3 == 0: cv.drawCircle(px, py, 8, glow(P['teal'], 0.5*kw*math.sin(math.pi*u), 6))

    # ---- the parents ----
    age_f = ease(seg(ta, q['grow0'] + 2, q['cane'] + 1.0)) * 0.4 + 0.6*ease(seg(ta, q['cane'], q['one'] + 1))
    age_m = ease(seg(ta, q['grow0'] + 2, q['cane'] + 1.0)) * 0.35 + 0.65*ease(seg(ta, q['both'] - 0.3, q['both'] + 1.2))
    # father
    fp = dict(STAND); fface = 1.0; fx = FX0
    if ta < q['sj'] - 0.6:
        # sitting on his heels on the ground, arms open for his son's first steps, then a hug
        fp = dict(KNEEL_REST, torso=10, head=6, ua1=72, fa1=98, ua2=62, fa2=90)
        fp = blend(fp, dict(KNEEL_REST, torso=14, head=8, ua1=52, fa1=148, ua2=46, fa2=140), seg(ta, 2.5, 3.0))
        fface = -1.0
        fp = blend(fp, KNEEL_REST, seg(ta, q['sj'] - 1.0, q['sj'] - 0.6))
    elif ta < q['grow0'] + 1.0:
        fp = sujood_motion(ta, q['sj'], q['sj_up'], down=1.5, up=1.3, start=KNEEL_REST)   # straight down from sitting
        fp = blend(fp, STAND, seg(ta, q['sj_up'] + 1.4, q['grow0'] + 0.8))
    old_f = dict(STAND, hip=94, torso=26, head=16, ua1=36, fa1=30, ua2=-4, fa2=0)
    fp = blend(fp, old_f, age_f) if ta >= q['grow0'] + 0.8 else fp
    wob = window(ta, q['drop'], q['drop'] + 1.2, 0.3)
    fp = blend(fp, dict(old_f, torso=34, ua1=70, fa1=60), wob)                                    # wobbles when the cane slips
    if ta >= q['sj'] - 0.6 and ta < q['sj']: fface = lerp(-1.0, 1.0, ease(seg(ta, q['sj'] - 0.6, q['sj'] - 0.1)))
    if ta >= q['grow0'] + 1.0: fx = walk_x(ta, q['grow0'] + 1.0, q['grow0'] + 2.4, FX0, FX)
    fJ = figure(cv, fx, fp, fface, PAR, 1.0, heart='light', heart_a=0.45 + 0.55*seg(ta, q['kind'], q['kind'] + 1.5), width=11, glow_r=8)
    cane_a = seg(ta, q['cane'] - 0.2, q['cane'] + 0.6)
    if cane_a > 0:
        fall = seg(ta, q['drop'], q['drop'] + 0.6) * (1 - seg(ta, q['pick'] + 0.2, q['pick'] + 0.25))
        held_by_son = window(ta, q['pick'] + 0.2, q['give'] + 0.9, 0.01) > 0.5 and ta < q['give'] + 0.9
        if held_by_son:
            hx2, hy2 = J['hands'][0]
            cv.drawLine(hx2, hy2 - 8, hx2 - 10, hy2 + 150, stroke((150, 116, 84), cane_a, 6))
        else:
            cane_line(cv, fJ, 1, cane_a, fall)
    # mother
    mx, mface = MX, 1.0
    if ta < q['sj'] - 0.6:
        # sitting on her heels beside them, she lets go of his hands and watches him walk
        mp = blend(dict(KNEEL_REST, torso=12, head=6, ua1=62, fa1=84, ua2=52, fa2=78), dict(KNEEL_REST, torso=4, head=2, ua1=30, fa1=118), seg(ta, 0.3, 1.1))
    elif ta < q['grow0'] + 0.5:
        mp = blend(dict(KNEEL_REST, torso=4, ua1=30, fa1=118), dict(KNEEL_DUA, fa1=150 + 3*math.sin(tv*1.6), fa2=145 + 3*math.sin(tv*1.6)), seg(ta, q['sj'] - 0.6, q['sj'] + 0.4))
        mp = blend(mp, STAND, seg(ta, q['sj_up'] + 0.8, q['grow0'] + 0.4))
    else:
        mp = STAND
    old_m = dict(STAND, hip=96, torso=18, head=14, ua1=14, fa1=40, ua2=10, fa2=36)
    if ta >= q['grow0'] + 0.5: mp = blend(mp, old_m, age_m)
    mp = blend(mp, dict(old_m, head=-8), seg(ta, q['kind'], q['kind'] + 1.2))                     # lifts her head at the kind words
    mJ = figure(cv, mx, mp, mface, PAR, 1.0, s=SC*0.95, heart='light', heart_a=0.45 + 0.55*seg(ta, q['kind'] + 0.3, q['kind'] + 1.8), width=11, glow_r=8)
    scarf(cv, mJ)
    # spotlight: أحدهما (father) … أو كلاهما (both)
    sp1 = window(ta, q['one'] - 0.2, q['both'] + 0.2, 0.5); sp2 = window(ta, q['both'], q['drop'], 0.5)
    if sp1 > 0: cv.drawCircle(FX, FLOOR - 150, 170, glow(GOLD, 0.12*sp1, 50))
    if sp2 > 0: cv.drawCircle((FX + MX)/2, FLOOR - 150, 230, glow(GOLD, 0.12*sp2, 60))
    # «وبالوالدين إحسانا»: light links the three hearts while he grows
    lk = window(ta, q['grow0'], q['grow1'] + 1.0, 0.6)
    if lk > 0:
        for a_, b_ in ((fJ, J), (mJ, J)):
            cv.drawLine(*a_['heart'], *b_['heart'], glow_stroke(P['teal'], 0.6*lk, 4, 7)); cv.drawLine(*a_['heart'], *b_['heart'], stroke((225, 250, 242), 0.7*lk, 1.4))
    # «واخفض لهما جناح الذل من الرحمة»: a wing of light lowers around them
    wa = seg(ta, q['wing'] - 0.3, q['wing'] + 0.6) * (1 - 0.45*seg(ta, q['dua'] + 1, q['dua'] + 3))
    if wa > 0:
        wing(cv, (J['sh'][0] + 4, J['sh'][1] - 4), 400, seg(ta, q['wing_dn'], q['wing_dn'] + 1.6), seg(ta, q['wing'] - 0.3, q['wing'] + 1.0), wa, tv)
        cv.drawCircle((FX + MX)/2, FLOOR - 140, 260, glow(GOLD, 0.10*wa*seg(ta, q['wing_dn'], q['gold']), 60))
    # «كما ربياني صغيرا»: a golden memory of them carrying him when he was small
    ma = seg(ta, q['mem'], q['mem'] + 1.2)
    if ma > 0:
        sw = math.sin(tv*2.2); lift = max(0.0, sw)                     # "one, two, three… whee": they swing him up between them
        yJ = fig_joints(785, dict(STAND, torso=8, head=4, ua1=62, fa1=74, ua2=-6, fa2=-2), 1, SC*0.82, -6)
        mJ2 = fig_joints(955, dict(STAND, torso=8, head=4, ua1=62, fa1=74, ua2=-6, fa2=-2), -1, SC*0.78, -6)
        cJ = fig_joints(870 + 10*sw, dict(STAND, ua1=148, fa1=160, ua2=-148, fa2=-160, head=-8,
                                           th1=8 + 40*lift, sh1=-45*lift, th2=-4 + 30*lift, sh2=-55*lift), 1, SC*0.42, -6 - 62*lift)
        for JJ in (yJ, mJ2): draw_fig(cv, JJ, GOLD, 0.42*ma, 10, None, 1, 10)
        scarf(cv, mJ2, 0.42*ma, (250, 226, 180))
        for hp, ch in ((yJ['hands'][0], cJ['hands'][1]), (mJ2['hands'][0], cJ['hands'][0])):   # their hands holding his
            cv.drawLine(*hp, *ch, stroke(GOLD, 0.5*ma, 5))
        sm = seg(ta, q['small'], q['small'] + 0.8)
        draw_fig(cv, cJ, (255, 244, 220), (0.5 + 0.5*sm)*ma, 10 + 8*sm, 'light', sm, 10)
        if sm > 0: cv.drawCircle(cJ['head'][0], cJ['head'][1] + 30, 70, glow(GOLD, 0.35*sm*ma, 30))
    cv.restore()
