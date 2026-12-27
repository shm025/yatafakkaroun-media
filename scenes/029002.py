"""Al-'Ankabut 29:2 — أَحَسِبَ ٱلنَّاسُ أَن يُتْرَكُوٓا۟ أَن يَقُولُوٓا۟ ءَامَنَّا وَهُمْ لَا يُفْتَنُونَ
Concept (Ibn Kathir / al-Sa'di: belief is tested, so the truthful are made distinct from the rest):
 hook (frame 1)  «هل يكفي أن تقول: آمنتُ؟» — a bright morning, four people walking together, "you" among them.
 أحسب الناس أن يتركوا   they walk easily through a calm, flowered morning.
 أن يقولوا آمنا         one by one their hearts light up (they say "we believe").
 وهم                    the sky darkens; storm clouds roll in.
 لا يفتنون               the test: a headwind of dust and rain hits them. One turns back and leaves, his heart going
                         dark; one sinks to his knees, head down; "you" and one other lean into the wind, shield
                         their faces and keep walking, step by step.
 ending                 a ray of light reaches the two who kept going; the wind goes still around them; hearts bright.
Words: 0 أَحَسِبَ 1 ٱلنَّاسُ 2 أَن 3 يُتْرَكُوٓا۟ 4 أَن 5 يَقُولُوٓا۟ 6 ءَامَنَّا 7 وَهُمْ 8 لَا 9 يُفْتَنُونَ
"""
import math
from reelkit.kit import *

LEAD_IN = 0.8
FADE_IN = 0
TAIL = 5.0
END_CTA = 'أرسلها لشخص يمرّ بابتلاء… ليثبت'

SLATE = (132, 150, 182)
# (start x, role): role 'you', 'firm' (keeps going), 'back' (turns back), 'sink' (falls to his knees)
GROUP = [(40, 'back'), (180, 'sink'), (395, 'you'), (550, 'firm')]
V_EASY, V_WIND = 22, 10          # px/s

def plan(T):
    return dict(hearts=[T[6] - 0.1 + 0.3*j for j in range(4)], dark0=T[7] - 0.3, dark1=T[8] + 0.6,
                wind=T[8] - 0.4, back=T[9] + 0.2, sink=T[9] + 0.9, ray=T[9] + 3.4)

def storm(ta, q):
    return ease(seg(ta, q['dark0'], q['dark1']))

def background(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); st = storm(ta, q)
    u = 0.62 - 0.52*st + 0.18*ease(seg(ta, q['ray'], q['ray'] + 2.0))
    dawn_sky(cv, tv, u, sun_x=860, star_a=0.5)
    hills(cv, u)
    near_slopes(cv, u, left=60, right=1020, h=90)
    if st > 0.01:
        cv.drawRect(skia.Rect(0, 0, W, FLOOR), fill((14, 18, 30), 0.35*st))
        for j, (cx, cy, w) in enumerate(((260, 820, 420), (640, 790, 480), (960, 840, 380))):
            dark_cloud(cv, cx + 30*math.sin(tv*0.3 + j), cy, 0.95*st, w, tv + j)

def _x(ta, x0, t_wind, t_stop=None):
    """Distance-based position: easy walk, then slow progress into the headwind."""
    if ta < t_wind: return x0 + V_EASY*(ta + 1.0)
    x = x0 + V_EASY*(t_wind + 1.0)
    return x + V_WIND*(ta - t_wind)

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); st = storm(ta, q)
    calm = ease(seg(ta, q['ray'] + 0.6, q['ray'] + 2.4))

    # the calm morning: flowers along the path (wilt into the dark as the storm comes)
    garden(cv, tv, 1.2*(1 - 0.7*st), ox=540, seed=29, n=50, spread=0.2, x0=20, x1=1060)

    # light reaching the ones who stayed firm
    ra = ease(seg(ta, q['ray'], q['ray'] + 1.2))
    xy = _x(ta, 395, q['wind'])
    side_ray(cv, xy + 70, a=ra, w=380, tv=tv, from_x=xy + 480)
    aura(cv, xy - 160, xy + 300, amount=0.5*ra)

    for j, (x0, role) in enumerate(GROUP):
        ha = seg(ta, q['hearts'][j], q['hearts'][j] + 0.5)
        x, face, a = _x(ta, x0, q['wind']), 1, 1.0
        p = walk(x*0.036)
        lean = dict(p, torso=17, head=10, ua1=78, fa1=150)                       # leaning into the wind, arm shielding his face
        p = blend(p, lean, seg(ta, q['wind'], q['wind'] + 0.6))
        if role == 'back':
            tb = q['back']
            if ta > tb:
                xt = _x(tb, x0, q['wind'])
                face = lerp(1, -1, seg(ta, tb, tb + 0.7))
                x = xt - 70*max(0, ta - tb - 0.6)
                p = blend(dict(walk(xt*0.036), torso=10), walk(x*0.036), seg(ta, tb, tb + 0.6))
                p = dict(p, head=26)
            a = 1 - seg(ta, tb + 2.4, tb + 3.6)
            ha *= 1 - seg(ta, tb - 0.2, tb + 0.8)
        elif role == 'sink':
            ts = q['sink']
            if ta > ts:
                x = _x(ts, x0, q['wind'])
                p = blend(dict(walk(x*0.036), torso=17), CROUCH, seg(ta, ts, ts + 0.6))
                p = blend(p, KNEEL_SAD, seg(ta, ts + 0.5, ts + 1.3))
                p = dict(p, head=p.get('head', 0) + 3*math.sin(tv*1.3)*seg(ta, ts + 1.3, ts + 2))
            ha *= 1 - 0.85*seg(ta, ts, ts + 1.4)
        else:
            if role == 'you': ha = min(1, ha + 0.5*ra)
            else: ha = min(1, ha + 0.4*ra)
            p = blend(p, dict(p, torso=4, head=-6, ua1=12, fa1=8), calm)          # stands upright once the wind stills
        col = P['main'] if role == 'you' else SLATE
        heart = 'light' if ha > 0.02 else 'hollow'
        if a > 0.01:
            figure(cv, x, p, face, col, a*(1.0 if role == 'you' else 0.92), heart=heart, heart_a=ha,
                   width=12 if role == 'you' else 10, glow_r=11 if role == 'you' else 5)
        if ta > q['hearts'][j] and ta < q['hearts'][j] + 0.8:               # small pulse when the heart lights
            J = fig_joints(x, p, face)
            pu = seg(ta, q['hearts'][j], q['hearts'][j] + 0.8)
            cv.drawCircle(*J['heart'], 10 + 46*pu, glow_stroke(P['teal'], 0.7*(1 - pu), 3, 8))

def foreground(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    q = plan(T); st = storm(ta, q)
    wind = seg(ta, q['wind'], q['wind'] + 0.8)
    calm = ease(seg(ta, q['ray'] + 0.6, q['ray'] + 2.4))
    xy = _x(ta, 395, q['wind'])
    if wind > 0.01:
        cv.save(); cv.clipRect(skia.Rect(0, 860, W, FLOOR))
        rain(cv, tv, a=0.85*wind*(1 - 0.6*calm), n=110); cv.restore()
        dust_storm(cv, tv, a=wind*(1 - 0.85*calm), y0=950, y1=1395, n=90)
    hk = 1 - seg(tv, 1.7, 2.3)
    if hk > 0:
        draw_text_center(cv, text_image('هل يكفي أن تقول:', 76, (255, 255, 255), font='Tajawal-Bold.ttf'), W/2, 870, hk)
        draw_text_center(cv, text_image('آمنتُ؟', 112, (255, 226, 180), font='Tajawal-Bold.ttf'), W/2, 990, hk)
