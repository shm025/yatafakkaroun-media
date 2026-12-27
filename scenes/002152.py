"""Al-Baqarah 2:152 — فَٱذْكُرُونِىٓ أَذْكُرْكُمْ وَٱشْكُرُوا۟ لِى وَلَا تَكْفُرُونِ
Concept: a busy grey evening — "you" hurries along among rushing people, head down. With فاذكروني he stops,
kneels, hand on his heart, and beads of remembrance rise from it. With أذكركم a ray of light comes down onto him
and the whole world turns to dawn (Allah remembers whoever remembers Him — shown only as light, never depicted).
With واشكروا لي blessings bloom around him (garden, a fruit tree) and he goes down into sujood of thanks.
With ولا تكفرون a grey hurrying man walks past his own tree without a glance; it withers behind him.
"You" rises from sujood into kneeling du'a with hands raised.
 hook (frame 1)  «متى آخر مرة ذكرتَ الله؟» — moving crowd, "you" walking, dusk.
Words: 0 فَٱذْكُرُونِىٓ 1 أَذْكُرْكُمْ 2 وَٱشْكُرُوا۟ 3 لِى 4 وَلَا 5 تَكْفُرُونِ
"""
import math
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 5.0
END_CTA = 'أرسلها لشخص تحبّ أن يذكره الله'

YOU = 470
SLATE = (120, 136, 166)
HEED_TREE = 905
# rushing people: start x, speed px/s, direction
CROWD = [(1180, 150, -1), (1400, 135, -1), (-120, 120, 1), (1650, 160, -1)]

def plan(T):
    stop = T[0] + 0.1
    return dict(stop=stop, kneel=stop + 0.4, hand=stop + 1.1, ray=T[1] - 0.15,
                bless=T[2], su=T[2] + 0.35, up=T[5] + 0.75, heed=T[4] - 0.6)

def dawn(ta, T, q):
    return 0.5 + 0.42*ease(seg(ta, q['ray'], q['ray'] + 2.4))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = dawn(ta, T, q)
    dawn_sky(cv, tv, u, sun_x=760, star_a=0.8)
    hills(cv, u)
    near_slopes(cv, u, left=120, right=960, h=100)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); u = dawn(ta, T, q)

    # أذكركم: light comes down onto him
    ra = ease(seg(ta, q['ray'], q['ray'] + 1.0))
    side_ray(cv, YOU, a=ra, w=320, tv=tv, from_x=YOU + 420)
    aura(cv, YOU - 200, YOU + 200, amount=0.55*ra)
    rising_light(cv, tv, YOU - 170, YOU + 170, amount=0.6*ra)

    # واشكروا لي: blessings bloom around him
    gu = 1.2*ease(seg(ta, q['bless'], q['bless'] + 2.6))
    garden(cv, tv, gu, ox=YOU, seed=8, n=60, spread=0.7, x0=40, x1=760)
    round_tree(cv, 175, FLOOR, 0.85*ease(seg(ta, q['bless'] + 0.3, q['bless'] + 1.6)), fruit=(250, 196, 120))

    # the heedless one's tree: full of fruit, then withers as he walks past it (ولا تكفرون)
    ht = seg(ta, q['bless'] + 0.6, q['bless'] + 1.6)
    wither = ease(seg(ta, T[5], T[5] + 1.8))
    round_tree(cv, HEED_TREE, FLOOR, 0.8*ht, a=1 - 0.35*wither, fruit=(250, 196, 120), fruit_a=1 - wither, bare=wither)

    # rushing crowd at the start (fades as the world changes)
    ca = 1 - seg(ta, q['ray'], q['ray'] + 1.2)
    if ca > 0.01:
        for i, (x0, sp, d) in enumerate(CROWD):
            x = x0 + d*sp*k.tv
            if -150 < x < W + 150:
                figure(cv, x, walk(x*0.036*d), d, SLATE, 0.85*ca, heart='hollow', width=10, glow_r=4)

    # the heedless man: hurries in from the right, phone in hand, past his tree, never looks up
    if ta > q['heed']:
        hx = walk_x(ta, q['heed'], q['heed'] + 5.0, 1180, 720)
        hp = walk(hx*0.036)
        hp = dict(hp, head=32, ua1=34, fa1=118)
        ha = seg(ta, q['heed'], q['heed'] + 0.4) * (1 - seg(ta, T[5] + 2.4, T[5] + 3.4))
        J = figure(cv, hx, hp, -1, P['heed'], 0.9*ha, heart='hollow', width=10, glow_r=4)
        phone_glow(cv, tv, J['hands'][0][0] - 4, J['hands'][0][1] - 12, a=ha, s=0.24)

    # "you"
    if ta < q['stop']:
        x = walk_x(ta, -0.8, q['stop'], 140, YOU)
        p = dict(walk(x*0.036), head=22)
    else:
        x = YOU
        p = blend(dict(walk(YOU*0.036), head=22), STAND, seg(ta, q['stop'], q['stop'] + 0.35))
        p = blend(p, CROUCH, seg(ta, q['kneel'], q['kneel'] + 0.45))
        p = blend(p, KNEEL_REST, seg(ta, q['kneel'] + 0.4, q['kneel'] + 0.9))
        hand = dict(KNEEL_REST, torso=0, head=8, ua1=-48, fa1=96)                 # hand on his heart, head lowered
        p = blend(p, hand, seg(ta, q['hand'], q['hand'] + 0.5))
        p = blend(p, dict(hand, head=-14), seg(ta, q['ray'] + 0.1, q['ray'] + 0.7))  # looks up into the light
        # sujood of thanks: kneeling → upright kneel → forehead down (no crouch)
        p = blend(p, KNEEL_UP, seg(ta, q['su'], q['su'] + 0.6))
        p = blend(p, SUJOOD, seg(ta, q['su'] + 0.55, q['su'] + 1.4))
        if ta >= q['up']:
            p = from_sujood(ta, q['up'], dur=1.7)
            p = dict(p, fa1=p['fa1'] + 3*math.sin(tv*1.6)*seg(ta, q['up'] + 1.0, q['up'] + 1.8))
    ha = 0.15 + 0.35*seg(ta, q['hand'], q['hand'] + 0.8) + 0.5*ra
    J = figure(cv, x, p, 1, P['main'], 1.0, heart='light', heart_a=min(1, ha), width=12, glow_r=11)

    # beads of remembrance rise from his heart
    if ta > q['hand'] + 0.2:
        hx, hy = J['heart']
        for j in range(8):
            t0 = q['hand'] + 0.2 + j*0.55
            b = seg(ta, t0, t0 + 2.2)
            if 0 < b < 1:
                e = ease(b)
                light_orb(cv, hx + 22*math.sin(j*1.9 + b*4), hy - 520*e, a=(1 - b)*0.95, r=8, col=P['teal'], tv=tv)

def foreground(cv, k):
    tv = k.tv
    hk = 1 - seg(tv, 1.7, 2.3)
    if hk > 0:
        draw_text_center(cv, text_image('متى آخر مرة', 80, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 870, hk)
        draw_text_center(cv, text_image('ذكرتَ الله؟', 104, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 985, hk)
