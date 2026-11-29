"""Ash-Sharh 94:5 — فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا
Concept: "you" kneels head-down under a dark cloud and rain (العسر). With the word يُسْرًا the rain stops, the cloud
drifts off, a soft beam of light falls on him and he rises with hands lifted. Ease comes *with* hardship.
Words: 0 فَإِنَّ 1 مَعَ 2 ٱلْعُسْرِ 3 يُسْرًا
"""
from reelkit.kit import *

TIMING_OVERRIDES = {}
X = 540

def actors(cv, k):
    ta, tv, T = k.ta, k.tv, k.T
    ease_t = T[3]
    hard = 1 - seg(ta, ease_t, ease_t + 1.2)
    dark_cloud(cv, X + 260*seg(ta, ease_t, ease_t+2.5), 820, a=hard*seg(tv, 0, 0.6), tv=tv)
    rain(cv, tv, a=hard*seg(tv, 0.2, 0.8), x0=X-220, x1=X+220)
    light_beam(cv, X, seg(ta, ease_t, ease_t+1.0))
    rising_light(cv, tv, X-160, X+160, amount=seg(ta, ease_t+0.3, ease_t+1.5)*0.9)
    pose = blend(KNEEL_SAD, KNEEL_REST, seg(ta, ease_t+0.2, ease_t+0.9))
    pose = blend(pose, STAND, seg(ta, ease_t+0.9, ease_t+1.9))
    pose = blend(pose, HANDS_UP, seg(ta, ease_t+1.9, ease_t+2.7))
    figure(cv, X, pose, 1, P['main'], heart='light', heart_a=0.35 + 0.65*seg(ta, ease_t, ease_t+1.5), width=12, glow_r=12)
