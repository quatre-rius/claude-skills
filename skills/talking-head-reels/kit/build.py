"""Edit decision list ("0 silences"): every line is split at its pauses into jump-cut segments.
In:  job.py, work/cuts.json, work/segwords.json, work/vadprob.npy
Out: work/edl.json (lines with word timings, segments, per-frame picture map, subtitle groups, titles), work/voice.wav"""
import sys, os, json, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import numpy as np, soundfile as sf
J = job(); P = J.P
CJ = json.load(open("work/cuts.json"))["lines"]; SW = json.load(open("work/segwords.json"))

# ---------------------------------------------------------------- segments on the output timeline
segs = []; t = 0.0; used_override = set()
for L in CJ:
    pi = L["piece"]; words = P[pi][2].split(); seg_of = list(SW[pi]["seg_of"])
    for (mpi, mj) in sorted(J.MERGE, reverse=True):         # keep a pause (both sides blink, no clean frame to cut on)
        if mpi != pi: continue
        L["segs"][mj] = [L["segs"][mj][0], L["segs"][mj + 1][1]]; del L["segs"][mj + 1]
        L["speech"][mj] = [L["speech"][mj][0], L["speech"][mj + 1][1]]; del L["speech"][mj + 1]
        seg_of = [g if g is None or g <= mj else g - 1 for g in seg_of]
    for k, w in enumerate(words):
        nxt = words[k + 1] if k + 1 < len(words) else None
        for (opi, ow, onext), sg in J.OVERRIDE.items():
            if opi == pi and ow == w and (onext is None or onext == nxt): seg_of[k] = sg; used_override.add((opi, ow, onext))
    if not (all(x is not None for x in seg_of) and seg_of == sorted(seg_of)): raise SystemExit(f"line {pi}: set OVERRIDE for {seg_of}")
    for j, ((a0, a1), (sp0, sp1)) in enumerate(zip(L["segs"], L["speech"])):
        ws = [w for w, g in zip(words, seg_of) if g == j]
        if not ws: raise SystemExit(f"line {pi} segment {j} has no words: fix OVERRIDE, or MERGE it with a neighbour")
        segs.append(dict(line=pi, j=j, a0=a0, a1=a1, sp0=sp0, sp1=sp1, words=ws, out0=t, out1=t + (a1 - a0))); t += a1 - a0
TOTAL = int(np.ceil(t * FPS - 1e-9))
segs[-1]["a1"] += TOTAL / FPS - t; segs[-1]["out1"] = TOTAL / FPS     # last segment runs to a whole frame
for n, s in enumerate(segs):
    s["n"] = n; s["zoom"] = J.ZOOMS[n % len(J.ZOOMS)]                 # punch in/out on every cut
    s["pic0"] = J.PIC_START.get((s["line"], s["j"]), s["a0"])          # source second where its picture starts (J/L-cut)
    s["b"] = s["out0"] + (s["pic0"] - s["a0"])                         # output second where its picture starts
segs[0]["b"] = 0.0
print(f"{len(segs)} segments, {TOTAL} frames = {TOTAL / FPS:.2f}s")
for key in set(J.OVERRIDE) - used_override: print(f"WARNING: OVERRIDE {key} matches no word (exact word, punctuation included)")
for key in set(J.PIC_START) - {(s["line"], s["j"]) for s in segs}: print(f"WARNING: PIC_START {key} matches no segment (numbering is after MERGE)")

# ---------------------------------------------------------------- picture map: output frame -> (source frame, zoom, segment)
vmap = []; q = 0
for k in range(TOTAL):
    tc = (k + 0.5) / FPS
    while q + 1 < len(segs) and tc >= segs[q + 1]["b"]: q += 1
    s = segs[q]; src = s["a0"] + (tc - s["out0"])
    nb = segs[q + 1]["b"] if q + 1 < len(segs) else TOTAL / FPS
    vmap.append((int(np.floor(src * FPS + 1e-6)), round(s["zoom"] * (1 + 0.012 * (tc - s["b"]) / max(1e-3, nb - s["b"])), 5), q))
for k in range(1, TOTAL):                                              # fine for the renderer; worth knowing
    if vmap[k][0] <= vmap[k - 1][0]: print(f"note: output {k / FPS:.2f}s jumps back in the recording (a take used out of order)")

# ---------------------------------------------------------------- word timing inside each segment
a16, sr16 = sf.read("src/audio.wav", dtype="float32"); hop = sr16 // 100
env = np.array([20 * np.log10(np.sqrt(np.mean(a16[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(a16) - hop, hop)])
env_s = np.convolve(env, np.ones(3) / 3, mode="same")
_vp = np.load("work/vadprob.npy")
def VP(t): m = (_vp[:, 0] > t - 0.05) & (_vp[:, 0] < t + 0.05); return float(_vp[m, 1].min()) if m.any() else 1.0
import lang
LP = lang.pack(LANG, BRAND)                                           # function words, glue pairs, syllable rule
SPECIAL = dict(LP["special"]); SPECIAL.update({k.lower(): v for k, v in J.SPECIAL.items()})
def syl(w):
    k = w.lower()
    return SPECIAL[k] if k in SPECIAL else LP["syllables"](k)
pieces = []
for L in CJ:
    pi = L["piece"]; mine = [s for s in segs if s["line"] == pi]; wout = []
    for s in mine:
        words = s["words"]; wts = [syl(w) + 0.35 for w in words]; s0, s1 = s["sp0"], s["sp1"]
        wts[-1] += 0.8                                                 # phrase-final lengthening
        lvl = np.percentile(env_s[int(s0 * 100):max(int(s0 * 100) + 2, int(s1 * 100))], 70)
        def spread(ta, tb, ws):
            """words over *voiced* time: quiet stretches (a breath, a closure) get little weight"""
            i0 = int(round(ta * 100)); i1 = max(i0 + 2, int(round(tb * 100)))
            cum = np.concatenate([[0], np.cumsum(np.where(env_s[i0:i1] > lvl - 18, 1.0, 0.15))])
            out = [ta]; acc = 0; tot = sum(ws)
            for wt in ws:
                acc += wt; out.append(ta + (tb - ta) * np.interp(acc / tot * cum[-1], cum, np.arange(len(cum))) / (len(cum) - 1))
            out[-1] = tb; return out
        bounds = spread(s0, s1, wts); fixed = {0: s0, len(words): s1}
        med = np.median(env_s[int(s0 * 100):max(int(s0 * 100) + 2, int(s1 * 100))])
        # punctuation -> real pauses: dips well below the line's level where Silero also dips (not a stop closure),
        # assigned to the commas in order (DP on distance to each comma's estimate, max 0.8 s; a comma may have no pause)
        PU = [j + 1 for j, w in enumerate(words[:-1]) if w.endswith((",", ":", "?", ".", ";"))]
        lo_i, hi_i = int(s0 * 100) + 8, int(s1 * 100) - 8; cand = []
        for i in range(lo_i + 1, hi_i - 1):
            if env_s[i] < med - 9 and env_s[i] <= env_s[i - 1] and env_s[i] <= env_s[i + 1] \
                    and env_s[i] == env_s[max(lo_i, i - 10):i + 11].min() and VP(i / 100) < 0.8:
                if not cand or i - cand[-1] >= 20: cand.append(i)
                elif env_s[i] < env_s[cand[-1]]: cand[-1] = i
        if PU and cand:
            est = [bounds[k] for k in PU]; CC = [c / 100 for c in cand]; nP, nC = len(PU), len(CC)
            dp = [[1e9] * (nC + 1) for _ in range(nP + 1)]; bk = [[None] * (nC + 1) for _ in range(nP + 1)]
            for c in range(nC + 1): dp[0][c] = 0.0
            for p_ in range(1, nP + 1):
                for c in range(nC + 1):
                    best = (dp[p_ - 1][c] + 0.8, ("skip", c))
                    for c2 in range(c):
                        d = abs(CC[c2] - est[p_ - 1])
                        if d <= 0.8 and dp[p_ - 1][c2] + d < best[0]: best = (dp[p_ - 1][c2] + d, ("take", c2))
                    dp[p_][c], bk[p_][c] = best
            c = min(range(nC + 1), key=lambda x: dp[nP][x])
            for p_ in range(nP, 0, -1):
                kind, c2 = bk[p_][c]
                if kind == "take": fixed[PU[p_ - 1]] = CC[c2]
                c = c2
        keys = sorted(fixed)
        for ka, kb in zip(keys, keys[1:]):
            sub = spread(fixed[ka], fixed[kb], wts[ka:kb])
            for j in range(ka, kb + 1): bounds[j] = sub[j - ka]
        o = lambda x: s["out0"] + (x - s["a0"])
        for j, w in enumerate(words):
            wout.append(dict(w=w, s=round(o(bounds[j]), 4), e=round(o(bounds[j + 1]), 4), seg=s["n"],
                             last_in_seg=(j == len(words) - 1), first_in_seg=(j == 0)))
    pieces.append(dict(i=pi, text=P[pi][2], words=wout, out0=mine[0]["out0"] * FPS, out1=mine[-1]["out1"] * FPS, segs=[s["n"] for s in mine]))

# ---------------------------------------------------------------- subtitle groups (DP; never end on a function word)
FUNC = LP["function_words"]; GLUE = set(LP["glue"])
GLUE |= set(J.GLUE)
def group_cost(ws, last_in_line, nxt):
    txt = " ".join(x["w"] for x in ws); n = len(txt); dur = ws[-1]["e"] - ws[0]["s"]
    if len(ws) > 1 and n > 25: return 1e9
    if any(x["w"].endswith((".", "?", "!")) for x in ws[:-1]): return 1e9
    c = 8 + 0.07 * (n - 15) ** 2 + (18 if any(x["last_in_seg"] for x in ws[:-1]) else 0)
    last = ws[-1]["w"]
    if not last_in_line:
        if last.lower() in FUNC: c += 45
        if last.endswith((",", ":", ";")): c -= 28
        if ws[-1]["last_in_seg"]: c -= 12
        if nxt is not None and (last, nxt["w"]) in GLUE: c += 70
    if len(ws) == 1 and len(last) < 9: c += 22
    if dur < 0.42: c += (0.42 - dur) * 150
    return c
groups = []
for p in pieces:
    Wd = p["words"]; n = len(Wd); best = [0.0] + [1e18] * n; back = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 6), j):
            c = best[i] + group_cost(Wd[i:j], j == n, Wd[j] if j < n else None)
            if c < best[j]: best[j] = c; back[j] = i
    cut = []; j = n
    while j > 0: cut.append((back[j], j)); j = back[j]
    for i, j in reversed(cut): g = Wd[i:j]; groups.append(dict(piece=p["i"], words=g, s=g[0]["s"] - 0.05, e=g[-1]["e"] + 0.12))
for g, nx in zip(groups, groups[1:]):
    if nx["s"] - g["e"] < 0.3 or nx["piece"] == g["piece"]: g["e"] = nx["s"]
groups[-1]["e"] = min(groups[-1]["e"], TOTAL / FPS); groups[0]["s"] = max(0.0, groups[0]["s"])

# ---------------------------------------------------------------- titles behind the head (start never before a picture cut)
titles = []
for (pi, word, lines, kicker, dur) in J.TITLES:
    p = pieces[pi]
    if word is None: s = max(p["out0"] / FPS + 0.03, segs[p["segs"][0]]["b"])
    else:
        w0 = next((w for w in p["words"] if word.lower() in w["w"].lower()), None)
        if w0 is None: raise SystemExit(f"TITLES: no word containing {word!r} in line {pi}")
        s = max(w0["s"] - 0.06, segs[w0["seg"]]["b"]) if w0["first_in_seg"] else w0["s"] - 0.06
    e = p["out1"] / FPS - 0.05 if dur is None else TOTAL / FPS if dur == "end" else s + dur
    titles.append(dict(s=s, e=e, lines=lines, kicker=kicker, piece=pi))
json.dump(dict(fps=FPS, total=TOTAL, wipe_frame=TOTAL - J.WIPE_FRAMES, pieces=pieces,
               segs=[{k: s[k] for k in ("n", "line", "j", "a0", "a1", "out0", "out1", "zoom", "pic0", "b")} for s in segs],
               vmap=vmap, groups=groups, titles=titles), open("work/edl.json", "w"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- audio: sample-exact slices, 6 ms edge fades, voice chain
if not os.path.exists("work/raw48.wav"):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "src/raw.mp4", "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_f32le", "work/raw48.wav"], check=True)
x, sr = sf.read("work/raw48.wav", dtype="float32"); out = []; acc = 0
for s in segs:
    i0 = int(round(s["a0"] * sr)); n_ = int(round(s["out1"] * sr)) - acc; acc += n_     # sample count follows the output clock
    seg = x[i0:i0 + n_].copy(); f = int(0.006 * sr)
    seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]; out.append(seg)
y = np.concatenate(out); assert abs(len(y) / sr - TOTAL / FPS) < 1e-3
sf.write("work/voice_raw.wav", y, sr, subtype="FLOAT")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "work/voice_raw.wav", "-af",
                "highpass=f=80,lowpass=f=15000,equalizer=f=200:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2,"
                "acompressor=threshold=-20dB:ratio=3:attack=6:release=110:makeup=3,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000,apad",
                "-t", f"{TOTAL / FPS:.5f}", "-ar", "48000", "-ac", "2", "work/voice.wav"], check=True)
for s in segs:
    print(f"S{s['n']:02d} L{s['line']:02d}.{s['j']} out {s['out0']:6.2f}-{s['out1']:6.2f} src {s['a0']:7.3f}-{s['a1']:7.3f} z{s['zoom']}"
          f"{'  pic@' + format(s['pic0'], '.3f') if s['pic0'] != s['a0'] else ''}  {' '.join(s['words'])[:58]}")
print("groups:", len(groups))
for g in groups: print(f"   {g['s']:6.2f}-{g['e']:6.2f}  {' '.join(w['w'] for w in g['words'])}")
for t_ in titles: print("title", t_["lines"][0][0], f"{t_['s']:.2f}-{t_['e']:.2f}")
