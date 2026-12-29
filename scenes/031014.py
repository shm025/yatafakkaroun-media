"""Luqman 31:14 — وَوَصَّيْنَا ٱلْإِنسَٰنَ بِوَٰلِدَيْهِ حَمَلَتْهُ أُمُّهُۥ وَهْنًا عَلَىٰ وَهْنٍۢ … إِلَىَّ ٱلْمَصِيرُ
Concept: who carried you before you could walk? A mother walks slowly, carrying a light (her child) inside her, the father
at her side holding her. With each «وهن» she stoops lower. The child is born; two years pass in two day-night cycles while
she holds him; at «عامين» he is weaned and takes his first steps. He grows into "you", goes into sujood in gratitude to
Allah («اشكر لي»), light flows to both parents («ولوالديك»), and at «إلي المصير» a ray of light comes down on all three.
 hook (frame 1)  «من حملك… قبل أن تمشي؟» over a bright, close shot of the mother walking with the glowing child inside her.
 ووصينا الإنسان بوالديه   the camera pulls back: the mother and the father walking together under a warm sky.
 حملته أمه              the light inside her grows.
 وهنا على وهن           she stoops lower on each «وهن», a hand on her back; the father holds her and they stop.
 وفصاله في عامين        she sits on her heels and holds the baby; the sky turns night→day twice (two years); he sits, then stands.
 أن اشكر لي            he walks on and grows into "you", then goes into sujood (approved sujood_motion).
 ولوالديك              light flows from his heart to both parents' hearts; he rises into du'a for them.
 إلي المصير            a ray of light comes down from the upper right onto all three; light rises from them.
Words: 0 ووصينا 1 الإنسان 2 بوالديه 3 حملته 4 أمه 5 وهنا 6 على 7 وهن 8 وفصاله 9 في 10 عامين 11 أن 12 اشكر 13 لي
       14 ولوالديك 15 إلي 16 المصير
"""
import math
from reelkit.kit import *

FADE_IN = 0
TAIL = 4.2
END_CTA = 'أرسلها لأمّك… وقل لها: شكرًا'

PAR = (196, 210, 226)                # parents' colour
MX0, MX1 = 130, 345                  # mother walks from MX0 to MX1
FDX = -125                           # father walks just behind her (to her left)
SX0, SX1 = 420, 735                  # the child: first steps → his sujood place

def plan(T):
    return dict(w1=T[7] + 0.6, sit=T[8] - 0.2, born=T[8] + 0.5, yrs0=T[8] + 0.3, yrs1=T[10] + 0.1,
                floor=T[9] - 0.3, standup=T[10] - 0.2, walk0=T[10] + 0.3, walk1=T[12] - 0.3,
                sj=T[12] - 0.25, sj_up=T[14] + 0.6, link=T[14] - 0.1, end=T[16] - 0.2)

def sky_u(ta, q):
    u = 0.92
    if ta > q['yrs0']:                                                  # two years: night and day twice
        v = seg(ta, q['yrs0'], q['yrs1'])
        u = 0.92 - 0.82*math.sin(math.pi*2*v)**2 if v < 1 else 0.92
    return lerp(u, 1.0, ease(seg(ta, q['end'], q['end'] + 1.6)))

def background(cv, k):
    q = plan(k.T); u = sky_u(k.ta, q)
    dawn_sky(cv, k.tv, u, sun_x=900, star_a=1.0)
    hills(cv, u)
    near_slopes(cv, u, left=120, right=1000, h=100)

def scarf(cv, J, a=1.0, col=(214, 224, 236)):
    """Mother's headscarf (same as in 17:23-24)."""
    if a <= 0.01: return
    s = J['s']; hx, hy = J['head']; sx, sy = J['sh']
    p = skia.Path(); r = HR*s*1.32
    p.addCircle(hx, hy, r)
    d = skia.Path(); d.moveTo(hx - r*0.95, hy + r*0.2); d.quadTo(sx - r*1.1, sy - 4*s, sx - r*0.9, sy + 14*s)
    d.lineTo(sx + r*0.9, sy + 14*s); d.quadTo(sx + r*1.1, sy - 4*s, hx + r*0.95, hy + r*0.2); d.close()
    p = skia.Op(p, d, skia.PathOp.kUnion_PathOp) or p
    cv.drawPath(p, fill(col, 0.9*a))
    cv.drawCircle(hx, hy, HR*s*0.9, fill(PAR, a))

def baby(cv, x, y, a, s=1.0, ang=0.0):
    """A small swaddled baby, glowing, lying in her arms."""
    if a <= 0.01: return
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    body = skia.RRect.MakeRectXY(skia.Rect(-30*s, -12*s, 22*s, 12*s), 12*s, 12*s)
    cv.drawRRect(body, glow(P['main'], 0.5*a, 10))
    cv.drawRRect(body, fill((236, 242, 248), a))
    cv.drawCircle(30*s, -2*s, 13*s, glow(P['main'], 0.5*a, 8))
    cv.drawCircle(30*s, -2*s, 12*s, fill(P['main'], a))
    cv.restore()

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T)
    # camera: close on the mother in frame 1, then the full stage
    v = ease(seg(ta, 0.3, 3.2)); z = lerp(1.32, 1.0, v); cx = lerp(250, W/2, v)
    cv.save(); cv.translate(W/2, FLOOR); cv.scale(z, z); cv.translate(-cx, -FLOOR)

    # ---------- the mother ----------
    mx = walk_x(ta, -0.7, q['w1'], MX0, MX1)
    st1 = ease(seg(ta, T[5] - 0.1, T[5] + 0.6)); st2 = ease(seg(ta, T[7] - 0.1, T[7] + 0.7))   # وهنا … على وهن
    walking = ta < q['w1']
    carry = dict(torso=6 + 12*st1 + 12*st2, head=6 + 8*st1 + 10*st2, ua1=-4, fa1=72, ua2=-34 - 6*st2, fa2=18)
    mp = dict(walk(mx*0.036*0.8) if walking else STAND, **carry)                # hand under her belly, hand on her back
    mp['hip'] = mp.get('hip', 100) - 4*st1 - 6*st2
    mp = blend(mp, dict(STAND, **carry, hip=90), seg(ta, q['w1'] - 0.4, q['w1']))
    hold = dict(KNEEL_REST, torso=14, head=22, ua1=52, fa1=104, ua2=44, fa2=96)  # sits on her heels, cradling him
    mp = blend(mp, CROUCH, seg(ta, q['sit'], q['sit'] + 0.5))
    mp = blend(mp, hold, seg(ta, q['sit'] + 0.45, q['sit'] + 1.0))
    if ta > q['sit'] + 1.0:
        mp = dict(mp, torso=mp['torso'] + 3*math.sin(tv*2.4)*seg(ta, q['sit'] + 1.0, q['sit'] + 1.6)*(1 - seg(ta, q['floor'], q['floor'] + 0.4)))
    rest = dict(KNEEL_REST, torso=6, head=6, ua1=30, fa1=74, ua2=22, fa2=66)
    mp = blend(mp, dict(KNEEL_REST, torso=16, head=14, ua1=62, fa1=70, ua2=52, fa2=66), seg(ta, q['floor'], q['floor'] + 0.6))
    mp = blend(mp, rest, seg(ta, q['walk0'], q['walk0'] + 1.0))
    mp = blend(mp, dict(rest, head=-6), seg(ta, q['end'], q['end'] + 1.2))       # looks up at the light
    mJ = figure(cv, mx, mp, 1.0, PAR, 1.0, s=SC*0.95, heart='light',
                heart_a=0.45 + 0.55*seg(ta, q['link'] + 0.6, q['link'] + 1.6), width=11, glow_r=8)
    scarf(cv, mJ)
    # the light she carries (until he is born)
    hp, sp = mJ['hip'], mJ['sh']
    bx, by = lerp(hp[0], sp[0], 0.3) + 24*mJ['s'], lerp(hp[1], sp[1], 0.32)
    ga = 1 - seg(ta, q['born'] - 0.3, q['born'] + 0.2)
    if ga > 0:
        r = lerp(15, 26, ease(seg(ta, -0.5, T[5])))
        cv.drawCircle(bx, by, r*2.6, glow((255, 236, 196), 0.45*ga, r*1.6))
        cv.drawCircle(bx, by, r*(1 + 0.06*math.sin(tv*3)), fill((255, 246, 226), 0.95*ga))
    # weakness: a grey heaviness gathers over her on each «وهن», gone when he is born
    wk = (0.5*st1 + 0.5*st2)*(1 - seg(ta, q['born'], q['born'] + 1.2))
    if wk > 0.01:
        hx, hy = mJ['head']
        cv.drawOval(skia.Rect(hx - 130, hy - 130, hx + 90, hy + 10), glow((90, 96, 112), 0.4*wk, 40))

    # ---------- the father ----------
    fx = mx + FDX
    fp = dict(walk(fx*0.036*0.8) if walking else STAND, torso=8 + 8*st2, head=6 + 6*st2, ua1=78 - 10*st2, fa1=84, ua2=-4, fa2=-2)
    fp = blend(fp, CROUCH, seg(ta, q['sit'] + 0.2, q['sit'] + 0.7))
    fp = blend(fp, dict(KNEEL_REST, torso=8, head=12, ua1=54, fa1=70, ua2=14, fa2=60), seg(ta, q['sit'] + 0.65, q['sit'] + 1.2))
    fp = blend(fp, dict(KNEEL_REST, torso=4, head=2), seg(ta, q['walk0'], q['walk0'] + 1.0))
    fp = blend(fp, dict(KNEEL_REST, torso=2, head=-6), seg(ta, q['end'], q['end'] + 1.2))
    fJ = figure(cv, fx, fp, 1.0, PAR, 1.0, heart='light', heart_a=0.45 + 0.55*seg(ta, q['link'] + 0.4, q['link'] + 1.4), width=11, glow_r=8)

    # ---------- the child → "you" ----------
    ba = seg(ta, q['born'] - 0.4, q['born'] + 0.3)
    if ta < q['floor'] + 0.3:
        h1, h2 = mJ['hands']
        baby(cv, (h1[0] + h2[0])/2 - 4, (h1[1] + h2[1])/2 - 14, ba, s=0.95, ang=-8)
    else:
        g = ease(seg(ta, q['walk0'] + 0.3, q['walk1']))
        s = SC*lerp(0.38, 1.0, g)
        x = walk_x(ta, q['walk0'], q['walk1'], SX0, SX1)
        if ta < q['standup']:
            p = dict(SIT, ua1=60, fa1=80, ua2=50, fa2=70)                          # sits on the ground in front of her
        elif ta < q['walk0']:
            p = blend(dict(SIT, ua1=60, fa1=80, ua2=50, fa2=70), dict(STAND, ua1=70, fa1=80, ua2=60, fa2=70), seg(ta, q['standup'], q['walk0']))
        elif ta < q['walk1']:
            p = blend(walk(x*0.04), dict(STAND, ua1=70, fa1=80, ua2=60, fa2=70), 1 - seg(ta, q['walk0'], q['walk0'] + 0.5))
        else:
            p = sujood_motion(ta, q['sj'], q['sj_up'], down=1.5, up=1.3, start=STAND)
            p = dict(p, fa1=p['fa1'] + 3*math.sin(tv*1.6)*seg(ta, q['sj_up'] + 1.3, q['sj_up'] + 1.8))
        face = 1.0
        J = figure(cv, x, p, face, P['main'], 1.0, s=s, heart='light',
                   heart_a=0.4 + 0.6*seg(ta, q['sj'] + 1.5, q['sj'] + 2.5), width=12, glow_r=11)
        # «ولوالديك»: light flows from his heart to both parents
        lk = window(ta, q['link'], q['end'] + 4.0, 0.6)
        if lk > 0:
            for PJ in (mJ, fJ):
                (x0, y0), (x1, y1) = J['heart'], PJ['heart']
                cv.drawLine(x0, y0, x1, y1, glow_stroke(P['teal'], 0.5*lk, 4, 7))
                cv.drawLine(x0, y0, x1, y1, stroke((225, 250, 242), 0.6*lk, 1.4))
                for i in range(6):
                    u = (tv*0.5 + i/6) % 1
                    cv.drawCircle(lerp(x0, x1, u), lerp(y0, y1, u) - 26*math.sin(math.pi*u), 3,
                                  fill((236, 252, 246), 0.85*lk*math.sin(math.pi*u)))

    # «إلى المصير»: light rises from all three
    ra = seg(ta, q['end'], q['end'] + 1.4)
    if ra > 0: rising_light(cv, tv, MX0 - 60, SX1 + 100, amount=ra)
    cv.restore()

def foreground(cv, k):
    ta, tv = k.ta, k.tv
    q = plan(k.T)
    side_ray(cv, 470, a=ease(seg(ta, q['end'] - 0.2, q['end'] + 1.4)), w=760, tv=tv)
    hk = 1 - seg(tv, 2.1, 2.9)
    if hk > 0:
        draw_text_center(cv, text_image('من حملك', 80, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 640, hk)
        draw_text_center(cv, text_image('قبل أن تمشي؟', 96, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 760, hk)
