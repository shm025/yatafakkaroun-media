#!/usr/bin/env python3
"""Render a reference clip of a saved motion: python3 tools/motion_preview.py sujood → motions/sujood.mp4 + motions/sujood_sheet.png"""
import os, sys, subprocess, numpy as np, skia
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reelkit.kit import *

MOTIONS = {
    # name: (duration, pose_fn(t))
    'sujood': (7.5, lambda t: sujood_motion(t, t_down=0.8, t_up=4.6)),
    'sujood_to_stand': (8.5, lambda t: sujood_motion(t, t_down=0.8, t_up=4.6, end=STAND)),
}

def frame(pose):
    s = skia.Surface(W, 900); cv = s.getCanvas(); cv.translate(0, -(FLOOR - 650))
    sky(cv); floor_line(cv)
    figure(cv, W/2, pose, 1, P['main'], heart='light', width=12, glow_r=12)
    return np.ascontiguousarray(s.makeImageSnapshot().toarray()[..., :3][..., ::-1])

def main(name):
    dur, fn = MOTIONS[name]
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'motions')
    os.makedirs(root, exist_ok=True)
    out = f'{root}/{name}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x900', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(dur*FPS)): p.stdin.write(frame(fn(i/FPS)).tobytes())
    p.stdin.close(); p.wait()
    ts = np.linspace(0.3, dur-0.3, 10)
    ims = [Image.fromarray(frame(fn(t))).crop((W//2-260, 380, W//2+260, 760)).resize((260, 190)) for t in ts]
    S = Image.new('RGB', (260*len(ims), 190)); [S.paste(im, (i*260, 0)) for i, im in enumerate(ims)]
    S.save(f'{root}/{name}_sheet.png'); print(out)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'sujood')
