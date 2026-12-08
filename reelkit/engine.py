"""Reel engine: verse text + audio + scene module → 1080x1920 MP4 + cover JPG."""
import importlib.util, json, os, re, subprocess, types, numpy as np, skia
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from . import quran, timing, kit
from .kit import W, H, FPS, FLOOR, P, seg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'fonts')
BRAND = dict(name='لعلّهم يتفكّرون', handle='@yatafakkaroun_', cta='شاركها مع من تحب')
A0, TAIL = 0.6, 3.6   # defaults; a scene may set LEAD_IN / TAIL

def _font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)

def _mask(s, font, xy, anchor, direction='rtl'):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text(xy, s, font=font, fill=255, anchor=anchor, direction=direction, language='ar' if direction == 'rtl' else 'en')
    return np.asarray(im, np.float32)/255.

def load_scene(s, a, a2=None):
    path = os.path.join(ROOT, 'scenes', quran.tag(s, a, a2) + '.py')
    spec = importlib.util.spec_from_file_location(f'scene_{s}_{a}', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

class Reel:
    def __init__(self, s, a, a2=None, reuse_audio=False):
        self.s, self.a, self.a2 = s, a, (a2 if a2 and a2 != a else None)
        self.tag = quran.tag(s, a, self.a2)
        self.scene = load_scene(s, a, self.a2)
        self.words, starts, self.ayat, cuts, off = [], [], [], [], 0.0
        self.groups = []
        last_ay = self.a2 or a
        for ay in range(a, last_ay + 1):
            w = quran.words(s, ay)
            custom = getattr(self.scene, 'AUDIO_FILES', {}).get(ay)        # scene may supply its own recitation (audio/SSSAAA.mp3)
            f = os.path.join(ROOT, custom) if custom else quran.audio(s, ay)
            st, d = timing.word_starts(w, f)
            c0, c1 = 0.0, d
            k1 = getattr(self.scene, 'END_WORD', {}).get(ay)        # end partway through an ayah (inclusive word index; cut at the pause after it)
            cut_end = None
            if k1 is not None and k1 + 1 < len(w):
                e, _, hop = timing._energy(f)
                hint = getattr(self.scene, 'END_CUT', {}).get(ay)    # optional: audio seconds of the pause (auto-timing can drift)
                lo, hi = (hint - 0.3, hint + 0.3) if hint else (st[k1] + 0.5, max(st[k1] + 0.6, st[k1 + 1] - 0.03))
                i0, i1 = int(lo/hop), int(hi/hop)
                cut_end = (i0 + int(np.argmin(e[i0:i1])))*hop
                w, st = w[:k1 + 1], st[:k1 + 1]
                c1 = d = cut_end
            k0 = getattr(self.scene, 'START_WORD', {}).get(ay, 0)   # start partway into an ayah (cut at a waqf pause)
            if k0:
                e, _, hop = timing._energy(f)                   # cut at the quietest point of the pause before the word
                i0, i1 = int(max(0, st[k0] - 1.2)/hop), int(max(0, st[k0] - 0.05)/hop)
                cut = (i0 + int(np.argmin(e[i0:i1])))*hop
                w, st = w[k0:], st[k0:]
                st[0] = max(st[0], cut + 0.05)
            if self.a2:                                   # ranges: trim silence between ayat (keep a short breath)
                on, offs, d = timing.speech_bounds(f)
                tail, head = getattr(self.scene, 'AYAH_JOIN', (0.45, 0.12))   # breath kept between ayat (scene can tighten it)
                c0 = max(0.0, on - head) if ay > a else 0.0
                c1 = min(d, offs + tail) if ay < last_ay else d
            if k0: c0 = max(c0, cut)
            if cut_end is not None: c1 = min(c1, cut_end)
            seg_d = c1 - c0
            i0 = len(self.words)
            self.words += w; starts += [off + t - c0 for t in st]
            if self.a2:                                   # ayah-end ornament after each ayah in a range
                self.words.append(quran.ayah_marker(ay)); starts.append(off + max(st[-1] - c0 + 0.5, seg_d - 0.35))
            self.groups.append(list(range(i0, len(self.words))))
            self.ayat.append(dict(ayah=ay, start=off, end=off + seg_d, first=i0, last=i0 + len(w) - 1))
            cuts.append((f, c0, c1)); off += seg_d
        self.dur = off
        if len(cuts) == 1: self.audio = cuts[0][0]
        else:
            self.audio = os.path.join(quran.CACHE, self.tag + '.wav')
            inp = sum([['-i', f] for f, _, _ in cuts], [])
            fl = ''.join(f'[{i}:a]atrim={c0:.3f}:{c1:.3f},asetpts=PTS-STARTPTS,aresample=44100,'
                         f'afade=t=in:d=0.03,afade=t=out:st={c1-c0-0.12:.3f}:d=0.12[a{i}];' for i, (f, c0, c1) in enumerate(cuts))   # soft tail, no click
            fl += ''.join(f'[a{i}]' for i in range(len(cuts))) + f'concat=n={len(cuts)}:v=0:a=1[a]'
            if not (reuse_audio and os.path.exists(self.audio)):           # workers reuse the parent's file (no write race)
                tmp = self.audio + f'.{os.getpid()}.wav'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fl, '-map', '[a]', tmp], check=True)
                os.replace(tmp, self.audio)
            self.dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', self.audio],
                                            capture_output=True, text=True).stdout)
        for i, t in getattr(self.scene, 'TIMING_OVERRIDES', {}).items(): starts[i] = t
        self.T = starts
        self.A0 = getattr(self.scene, 'LEAD_IN', 1.6 if self.dur < 8 else 0.6)
        self.tail = getattr(self.scene, 'TAIL', TAIL)
        self.total = self.A0 + self.dur + self.tail
        self._layout()

    # ---------- text ----------
    def _layout(self):
        self.en_on = getattr(self.scene, 'EN', True)                   # English meaning as subtitles below the scene (Saheeh International)
        top, bottom, maxw = 150, 900, 920
        for size in (96, 88, 80, 76, 72, 68, 64, 60, 56, 52, 48, 44, 40, 36):
            f = _font('AmiriQuran-Regular.ttf', size); lh = int(size*1.93)
            wl = lambda ids: f.getlength(' '.join(self.words[j] for j in ids), direction='rtl', language='ar')
            lines = []
            for g in (self.groups if self.a2 else [list(range(len(self.words)))]):   # ranges: each ayah starts a new line
                cur = []
                for i in g:
                    if cur and wl(cur+[i]) > maxw: lines.append(cur); cur = []
                    cur.append(i)
                lines.append(cur)
            if top + lh*len(lines) <= bottom: break
        center = len(lines) <= 2 or bool(self.a2)
        self.lines = []
        for li, ids in enumerate(lines):
            y = top + lh*li + (max(0, 200 - 60*(len(lines)-2)) if center else 0)
            full = wl(ids)
            xr = W/2 + full/2 if center else 1000
            m = _mask(' '.join(self.words[j] for j in ids), f, (xr, y), 'ra')
            y0, y1 = max(0, int(y - size*0.6)), min(H, int(y + size*3.0))   # glyphs reach ~2.45×size below the anchor
            prefix = [0.0] + [wl(ids[:k]) for k in range(1, len(ids)+1)]
            self.lines.append(dict(ids=ids, xr=xr, y0=y0, y1=y1, band=m[y0:y1], prefix=prefix))
        self.text_bottom = top + lh*len(lines) + (max(0, 200 - 60*(len(lines)-2)) if center else 0)
        self.ink_bottom = self.text_bottom + int(0.55*size)                # Amiri's kasras/tails reach below the next-line anchor
        ui, uis = _font('Tajawal-Medium.ttf', 40), _font('Tajawal-Medium.ttf', 32)
        label_y = self.text_bottom + 44
        self.en = []
        if self.en_on:
            # Subtitle style: the meaning is split into short chunks (≤ 2 lines) shown one after another below the floor line,
            # timed by how far the recitation has got through the ayah, so it never piles up over the scene.
            en_y = getattr(self.scene, 'EN_Y', 1585)
            f = _font('EBGaramond.ttf', 40); lh = 52; maxw_en = 900
            def wrap(t):
                out, cur = [], ''
                for w in t.split():
                    tt = (cur + ' ' + w).strip()
                    if cur and f.getlength(tt) > maxw_en: out.append(cur); cur = w
                    else: cur = tt
                if cur: out.append(cur)
                return out
            for k, A in enumerate(self.ayat):
                txt = quran.translation(self.s, A['ayah'])
                clauses = [c.strip() for c in re.split(r'(?<=[,;:.?!])\s+', txt) if c.strip()]
                chunks, cur = [], ''
                for c in clauses:
                    tt = (cur + ' ' + c).strip()
                    if cur and len(wrap(tt)) > 2: chunks.append(cur); cur = c
                    else: cur = tt
                if cur: chunks.append(cur)
                BREAK = {'and', 'that', 'so', 'but', 'who', 'which', 'when', 'to', 'for', 'from', 'with', 'as', 'or', 'then', 'if', 'until'}
                def split_clause(c):
                    # a clause longer than 2 lines is split before a joining word (and, that, who…) near its middle
                    if len(wrap(c)) <= 2: return [c]
                    ws = c.split(); mid = len(ws)/2; best = None
                    for n in range(2, len(ws) - 1):
                        if ws[n].lower().strip('[("\'') in BREAK:
                            a_, b_ = ' '.join(ws[:n]), ' '.join(ws[n:])
                            if best is None or abs(n - mid) < abs(best[0] - mid): best = (n, a_, b_)
                    if best is None:
                        ls = wrap(c); return [' '.join(ls[n:n+2]) for n in range(0, len(ls), 2)]
                    return split_clause(best[1]) + split_clause(best[2])
                pieces = []
                for c in chunks: pieces += split_clause(c)
                total = sum(len(c) for c in pieces); acc = 0
                t_a0 = A['start'] + 0.2
                t_a1 = (self.ayat[k+1]['start'] if k + 1 < len(self.ayat) else self.dur + 0.3)
                span = max(0.5, (A['end'] if k + 1 == len(self.ayat) else t_a1) - t_a0)
                for n, c in enumerate(pieces):
                    t0 = t_a0 + span*acc/total; acc += len(c)
                    t1 = t_a1 if n + 1 == len(pieces) else t_a0 + span*acc/total
                    ls = wrap(c)
                    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
                    ytop = en_y - lh*len(ls)/2
                    for m_, ln in enumerate(ls): d.text((W//2, ytop + m_*lh), ln, font=f, fill=255, anchor='ma')
                    y0, y1 = int(ytop - 24), int(ytop + lh*len(ls) + 24)
                    m = np.asarray(im, np.float32)/255.
                    sh = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32)/255.
                    self.en.append(dict(band=m[y0:y1], shadow=np.clip(sh[y0:y1]*2.2, 0, 1), y0=y0, y1=y1, start=t0, end=t1))
        label_y = self.text_bottom + 44
        self.m_label = _mask(quran.label(self.s, self.a, self.a2), uis, (W//2, label_y), 'ma')
        self.m_cta = _mask(getattr(self.scene, 'END_CTA', BRAND['cta']), ui, (W//2, 1700), 'ma')   # scene can set its own end-card line
        self.m_name = np.maximum(_mask(BRAND['name'], uis, (W//2, 1785), 'ma'),
                                 0.8*_mask(BRAND['handle'], _font('Tajawal-Medium.ttf', 26), (W//2, 1830), 'ma', 'ltr'))
        self.xs = np.arange(W, dtype=np.float32)

    def _verse_mask(self, ta, fr):
        for L in self.lines:
            shown = [j for j in L['ids'] if ta >= self.T[j]]
            k = len(shown)
            if not k: continue
            a = min(1.0, (ta - self.T[L['ids'][k-1]])/0.3)
            x_done = L['xr'] - L['prefix'][k-1] + 6
            x_new = L['xr'] - L['prefix'][k] - 6
            col = np.where(self.xs >= x_done, 1.0, np.where(self.xs >= x_new, a, 0.0)).astype(np.float32)
            mm = (L['band'] * col[None, :])[..., None]
            sl = fr[L['y0']:L['y1']]
            fr[L['y0']:L['y1']] = sl*(1-mm) + np.array(P['text'], np.float32)*mm
        return fr

    # ---------- frame ----------
    _vig = None
    def frame(self, tv):
        ta = tv - self.A0
        k = types.SimpleNamespace(ta=ta, tv=tv, T=self.T, END=self.dur, words=self.words, AY=self.ayat)
        surf = skia.Surface(W, H); cv = surf.getCanvas()
        if hasattr(self.scene, 'background'): self.scene.background(cv, k)
        else:
            kit.sky(cv); kit.stars(cv, tv); kit.floor_line(cv)
        act = skia.Surface(W, H); ac = act.getCanvas(); ac.clear(skia.ColorTRANSPARENT)
        self.scene.actors(ac, k)
        img = act.makeImageSnapshot()
        cv.save(); cv.clipRect(skia.Rect(0, FLOOR, W, H)); cv.translate(0, 2*FLOOR); cv.scale(1, -1)
        rp = skia.Paint(); rp.setAlphaf(0.22); rp.setImageFilter(skia.ImageFilters.Blur(2, 3))
        cv.drawImage(img, 0, 0, skia.SamplingOptions(), rp); cv.restore()
        cv.drawRect(skia.Rect(0, FLOOR, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, FLOOR), (0, FLOOR+260)], [kit.C((6, 9, 16), 0), kit.C((6, 9, 16), 1)])))
        cv.drawImage(img, 0, 0)
        if hasattr(self.scene, 'foreground'): self.scene.foreground(cv, k)
        fr = surf.makeImageSnapshot().toarray()[..., :3][..., ::-1].astype(np.float32)
        if Reel._vig is None:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((xx-W/2)/(W*0.75))**2 + ((yy-H*0.55)/(H*0.65))**2)
            Reel._vig = np.clip(1 - 0.55*np.clip(d-0.45, 0, 1)**1.5, 0, 1)[..., None]
        fr *= Reel._vig
        fr = self._verse_mask(ta, fr)
        for E in self.en:                                                # subtitle chunks, one at a time, short cross-fades
            a = seg(ta, E['start'], E['start'] + 0.35) * (1 - seg(ta, E['end'] - 0.15, E['end'] + 0.2))
            if a > 0:
                sl = fr[E['y0']:E['y1']]*(1 - 0.5*a*E['shadow'][..., None])        # soft dark halo keeps it legible over light
                mm = (E['band']*0.9*a)[..., None]
                fr[E['y0']:E['y1']] = sl*(1-mm) + np.array((218, 230, 226), np.float32)*mm
        for mask, col, a in ((self.m_label, P['teal'], seg(ta, self.dur+0.1, self.dur+0.7)),
                             (self.m_cta, P['text'], 0.92*seg(ta, self.dur+0.5, self.dur+1.1)),
                             (self.m_name, P['teal'], 0.45*seg(tv, 0.3, 1.3))):
            if a > 0:
                mm = (mask*a)[..., None]; fr = fr*(1-mm) + np.array(col, np.float32)*mm
        fi = getattr(self.scene, 'FADE_IN', 0.5)                        # 0 = no fade from black: strong first frame
        fo = getattr(self.scene, 'FADE_OUT', 0.6)                       # 0 = no fade to black (e.g. a reel that continues into another part)
        f = (seg(tv, 0, fi) if fi > 0 else 1.0) * ((1 - seg(tv, self.total-fo, self.total)) if fo > 0 else 1.0)
        return np.clip(fr*f, 0, 255).astype(np.uint8)

    # ---------- outputs ----------
    def still(self, tv, path): Image.fromarray(self.frame(tv)).save(path)

    def contact_sheet(self, times, path, w=300):
        ims = [Image.fromarray(self.frame(t)).resize((w, int(w*H/W))) for t in times]
        S = Image.new('RGB', (w*len(ims), ims[0].height))
        for i, im in enumerate(ims): S.paste(im, (i*w, 0))
        S.save(path)

    def render(self, out_dir, workers=2):
        os.makedirs(out_dir, exist_ok=True)
        tag = self.tag
        n = int(self.total*FPS); parts = []
        chunks = [(i*n//workers, (i+1)*n//workers, f'{out_dir}/{tag}_part{i}.mp4') for i in range(workers)]
        with Pool(workers) as pool:                      # workers rebuild the Reel but reuse this one's audio file
            pool.starmap(_render_chunk, [(self.s, self.a, self.a2, a, b, p) for a, b, p in chunks])
        lst = f'{out_dir}/{tag}_parts.txt'
        open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for *_, p in chunks))
        silent = f'{out_dir}/{tag}_silent.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
        out = f'{out_dir}/{tag}.mp4'
        # optional sound effects from the scene: SFX = [(video_seconds, 'sfx/name.wav', gain), ...] — no music, ever
        sfx = getattr(self.scene, 'SFX', [])
        inp = ['-i', silent, '-i', self.audio] + sum([['-i', os.path.join(ROOT, f)] for _, f, _ in sfx], [])
        d0 = int(self.A0*1000)
        fl = f'[1:a]aresample=44100,aformat=channel_layouts=stereo,adelay={d0}|{d0},apad[v];'
        for j, (t, _, g) in enumerate(sfx):
            fl += f'[{j+2}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g},adelay={int(t*1000)}|{int(t*1000)},apad[s{j}];'
        fl += '[v]' + ''.join(f'[s{j}]' for j in range(len(sfx))) + (f'amix=inputs={len(sfx)+1}:normalize=0,' if sfx else '')
        fl += f'afade=t=out:st={self.total-1.2:.2f}:d=1.2[a]'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fl,
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
        cover = f'{out_dir}/{tag}_cover.jpg'
        Image.fromarray(self.frame(self.total-1.6)).save(cover, quality=92)
        for *_, p in chunks: os.remove(p)
        os.remove(lst); os.remove(silent)
        json.dump(dict(verse=f'{self.s}:{self.a}' + (f'-{self.a2}' if self.a2 else ''), words=self.words, starts=self.T, audio_dur=self.dur, total=self.total),
                  open(f'{out_dir}/{tag}_timing.json', 'w'), ensure_ascii=False, indent=1)
        return out, cover

_cache = {}
def _render_chunk(s, a, a2, f0, f1, path):
    r = _cache.get((s, a, a2)) or Reel(s, a, a2, reuse_audio=True); _cache[(s, a, a2)] = r
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(r.frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
