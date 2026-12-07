"""Word start times from the recitation itself.

1. Find pauses (energy valleys / silences) in the audio.
2. Waqf marks and long pauses split the verse into phrases; each phrase is mapped to a speech span.
3. Words inside a phrase are placed proportionally to letter count, snapped to nearby valleys.
Result is an estimate; overrides can be passed per word (scene.TIMING_OVERRIDES).
"""
import re, subprocess, numpy as np
from .quran import WAQF, HARAKAT

def _energy(path, hop=0.05):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.int16).astype(float); w = int(16000*hop)
    e = np.array([20*np.log10(np.sqrt((x[i:i+w]**2).mean())+1) for i in range(0, len(x)-w, w)])
    return e, len(x)/16000, hop

def _letters(w): return max(1, len(HARAKAT.sub('', w)))

def speech_bounds(path):
    """(start, end) of recitation inside the file, seconds.
    Uses the file's own silence as the reference (8 dB above the quietest edge), so a long held madd at the end of an ayah
    (e.g. «ٱلْوَكِيلُ» in 3:173, held ~2 s at an even level) is not mistaken for silence and cut off."""
    e, dur, hop = _energy(path)
    speech = e > (np.percentile(e, 20) + 0.35*(np.percentile(e, 90) - np.percentile(e, 20)))
    idx = np.where(speech)[0]
    on, off = idx[0]*hop, min(dur, (idx[-1]+1)*hop)
    quiet = min(e[:6].min(), e[-6:].min())
    loud = np.where(e > quiet + 8)[0]
    if len(loud):
        on, off = min(on, loud[0]*hop), max(off, min(dur, (loud[-1]+1)*hop))
    return on, off, dur

def word_starts(words, path):
    e, dur, hop = _energy(path)
    speech = e > (np.percentile(e, 20) + 0.35*(np.percentile(e, 90) - np.percentile(e, 20)))
    idx = np.where(speech)[0]
    t_on, t_off = idx[0]*hop, (idx[-1]+1)*hop
    # silent gaps inside speech (>=0.18 s)
    gaps, run = [], None
    for i in range(idx[0], idx[-1]):
        if not speech[i]:
            run = i if run is None else run
        elif run is not None:
            if (i-run)*hop >= 0.18: gaps.append((run*hop, i*hop))
            run = None
    valleys = [i*hop for i in range(2, len(e)-2) if e[i] == e[i-2:i+3].min() and e[i] < np.percentile(e, 60)]
    # phrase boundaries: after words ending with a waqf mark, matched to the nearest gap
    L = np.array([_letters(w) for w in words], float)
    cum = np.concatenate([[0], np.cumsum(L)]) / L.sum()
    est = lambda k: t_on + cum[k]*(t_off - t_on)
    anchors = {0: t_on}          # word index -> phrase start time
    gap_before = {}              # word index -> end time of previous phrase
    used = set()
    cand = [k for k in range(1, len(words)) if words[k-1][-1] in WAQF]
    # also allow unmarked long gaps to anchor (reciters sometimes breathe mid-verse)
    for k in cand + [k for k in range(1, len(words)) if k not in cand]:
        best = None
        for gi, (g0, g1) in enumerate(gaps):
            if gi in used: continue
            tol = 1.6 if k in cand else 0.5
            if abs(g1 - est(k)) < tol and (best is None or abs(g1-est(k)) < abs(gaps[best][1]-est(k))):
                best = gi
        if best is not None and (k in cand or gaps[best][1]-gaps[best][0] > 0.35):
            anchors[k] = gaps[best][1]; gap_before[k] = gaps[best][0]; used.add(best)
    # drop anchors that break monotonic order
    ks0, last = [], -1
    for k in sorted(anchors):
        if anchors[k] > last: ks0.append(k); last = anchors[k]
    ks = ks0 + [len(words)]
    ends = {k: (gap_before[k2] if k2 in gap_before else t_off) for k, k2 in zip(ks[:-1], ks[1:])}
    starts = [0.0]*len(words)
    for k, k2 in zip(ks[:-1], ks[1:]):
        t0, t1 = anchors[k], ends[k]
        Ls = L[k:k2]; c = np.concatenate([[0], np.cumsum(Ls)]) / Ls.sum()
        for j in range(k, k2):
            t = t0 + c[j-k]*(t1-t0)
            if j > k:
                near = [v for v in valleys if abs(v-t) < 0.35 and t0 < v < t1]
                if near: t = min(near, key=lambda v: abs(v-t))
            starts[j] = round(t, 2)
    for j in range(1, len(starts)):            # keep monotonic, min 0.12 s apart
        starts[j] = max(starts[j], starts[j-1] + 0.12)
    return starts, dur
