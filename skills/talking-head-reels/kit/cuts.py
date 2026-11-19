"""Acoustic cut list for every line in job.P: tight speech edges + every pause >= 0.13 s removed.  -> work/cuts.json
A 'run' is a stretch with energy above THR (noise floor + 17 dB).  Runs are speech if they are long, loud and Silero calls
them speech; short/quiet runs survive only when they hug speech (consonants, a final syllable after a stop closure).
Never trim edges by checking the transcript: Whisper 'hears' a clipped final word anyway.  Verify with qc.py edges."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
J = job(); P = J.P
a, sr = sf.read("src/audio.wav", dtype="float32")
HOP = 0.005
en, tt = energy_db(a, sr, HOP)
floor = noise_floor(a, sr); THR = floor + 17
enh, _ = energy_db(sosfilt(butter(6, 3500, "highpass", fs=sr, output="sos"), a), sr, HOP)    # high band: stop releases
vp = np.load("work/vadprob.npy")
def vprob(t): return np.interp(t, vp[:, 0], vp[:, 1])
gz = np.load("work/gaze.npy"); yaw = np.nan_to_num(gz[:, 1], nan=0.0); ymed = float(np.nanmedian(gz[:, 1]))
GAP_MIN, KEEP_AFTER, KEEP_BEFORE = 0.13, 0.04, 0.02       # a cut pause leaves ~0.06 s
PAD_START, PAD_END = 0.02, 0.05
idx = lambda t: int(round((t - tt[0]) / HOP))
def runs_of(mask, i0):
    out = []; i = 0; n = len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]: j += 1
            out.append((i0 + i, i0 + j - 1)); i = j
        else: i += 1
    return out
res = []
for pi, (s, e, text, opt) in enumerate(P):
    if "start" in opt: onset = opt["start"]                # forced start (skip a stutter or a false start)
    else:
        k = idx(s - 0.25)
        while vprob(tt[k]) < 0.5 and tt[k] < e: k += 1
        ts_ = tt[k]; j = k
        while en[j] >= THR + 6 and tt[j] > ts_ - 0.10: j -= 1   # back up to the onset but stop at breath level
        onset = tt[j + 1]
    i0, i1 = idx(onset), idx(min(e + 0.6, opt.get("hard_end", 1e9) + 0.3))
    R = [r for r in runs_of(en[i0:i1] >= THR, i0) if tt[r[0]] < min(e + 0.05, opt.get("hard_end", 1e9))]
    def is_speech(r):
        d = (r[1] - r[0] + 1) * HOP
        return d >= 0.15 and vprob(tt[r[0]:r[1] + 1]).max() >= 0.9 and en[r[0]:r[1] + 1].max() >= THR + 10
    sp = [is_speech(r) for r in R]; keep = list(sp); changed = True
    while changed:                                         # absorb consonant blips that hug kept speech
        changed = False
        for q, r in enumerate(R):
            if keep[q]: continue
            for q2 in (q - 1, q + 1):
                if 0 <= q2 < len(R) and keep[q2]:
                    gap = (r[0] - R[q2][1]) * HOP if q2 < q else (R[q2][0] - r[1]) * HOP
                    loud = en[r[0]:r[1] + 1].max() >= THR + 12 and (r[1] - r[0] + 1) * HOP >= 0.05 and tt[r[0]] < e + 0.05
                    if gap < 0.12 or (q2 < q and gap < 0.25 and loud):    # final syllable after a stop closure ("contrac-te")
                        keep[q] = True; changed = True; break
    if not any(sp): raise SystemExit(f"P{pi}: no speech between {onset:.2f} and {e:.2f}: fix its nominal times in job.P")
    first = next(q for q in range(len(R)) if sp[q]); last = max(q for q in range(len(R)) if sp[q])
    while first > 0 and keep[first - 1]: first -= 1
    while last < len(R) - 1 and keep[last + 1]: last += 1
    K = [r for q, r in enumerate(R) if first <= q <= last and keep[q]]
    start = tt[K[0][0]] - PAD_START if "start" not in opt else opt["start"]
    end = tt[K[-1][1]] + PAD_END
    q0 = K[-1][1]                                          # a final t/k/p release can sit just under THR: catch it in the high band
    burst = [q for q in range(q0 + 1, min(len(enh), q0 + 24)) if enh[q] - enh[q - 6:q].min() > 10]
    if burst: end = max(end, tt[burst[-1]] + 0.03)
    if "hard_end" in opt: end = min(end, opt["hard_end"])
    gaps = []
    for ra, rb in zip(K, K[1:]):
        g0, g1 = tt[ra[1]], tt[rb[0]]
        if g1 - g0 >= GAP_MIN: gaps.append((round(g0 + KEEP_AFTER, 3), round(g1 - KEEP_BEFORE, 3), round(g1 - g0, 3)))
    segs = []; cur = start
    for g in gaps: segs.append([round(cur, 3), g[0]]); cur = g[1]
    segs.append([round(cur, 3), round(end, 3)])
    seg_speech = []                                        # first onset / last offset inside each segment (for word timing)
    for s0, s1 in segs:
        rr = [r for r in K if tt[r[0]] >= s0 - 1e-6 and tt[r[1]] <= s1 + 1e-6] or K
        seg_speech.append([round(max(s0, tt[rr[0][0]]), 3), round(min(s1, tt[rr[-1][1]]), 3)])
    f0, f1 = int(start * FPS), int(end * FPS) + 1
    gl = [((f0 + x) / FPS, (f0 + y + 1) / FPS) for x, y in runs_of(np.abs(yaw[f0:f1] - ymed) > 0.14, 0)]
    res.append(dict(piece=pi, start=round(start, 3), end=round(end, 3), gaps=gaps, segs=segs, speech=seg_speech, glances=gl))
    print(f"P{pi:02d} {start:7.3f}-{end:7.3f} ({end - start:5.2f}s, -{sum(g[1] - g[0] for g in gaps):.2f}s) nominal {s:.2f}-{e:.2f}")
    for g in gaps: print(f"      cut {g[0]:.3f}-{g[1]:.3f}  (pause {g[2]:.2f}s)")
    if gl: print("      HEAD TURNED:", ", ".join(f"{x:.2f}-{y:.2f}" for x, y in gl))
json.dump(dict(thr=float(THR), floor=float(floor), lines=res), open("work/cuts.json", "w"), indent=1)
print(f"segments {sum(len(r['segs']) for r in res)}, speech total {sum(sum(b - a_ for a_, b in r['segs']) for r in res):.2f}s")
