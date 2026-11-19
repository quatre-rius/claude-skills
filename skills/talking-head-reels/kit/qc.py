"""Checks.  reel qc CMD [args]   (look at every image it writes before going on)
edges start|end|cuts   spectrogram + energy around every line start / end / removed pause -> work/qc_edges_<mode>.png
line N [t0 t1]         one line: spectrogram, energy, Silero, head yaw, segments -> work/qc_line_NN.png
cuts                   pauses left in the edit (>= 100 ms) + frames either side of every cut -> work/qc_cuts.jpg
eyes                   eye strips around every cut, as the viewer sees them -> work/qc_eyes.jpg
eyesat L:t0:t1 ...     big eye strips over SOURCE seconds (choose PIC_START frames) -> work/qc_eyesat.jpg
gaze                   head turns anywhere in the edit (what the viewer sees), with source times
silhouette T,T,...     person matte at OUTPUT seconds + the job's panel places -> work/qc_silhouette.jpg
asr                    re-transcribe the delivered file line by line next to the script (missing / doubled words)
pauses                 just the pause list of 'cuts' (every pause >= 100 ms still in the edit)
frames T,T,...         frames of the delivered file at output seconds -> work/qc_frames.jpg"""
import sys, os, json, subprocess, difflib, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CMD, ARGS = sys.argv[1], sys.argv[2:]
J = job()

def grab(path, frames, fmt="rgb24", fps=True):
    """selected frame numbers (30 fps grid) from a video -> {n: array}"""
    frames = sorted(set(frames)); expr = "+".join(f"eq(n\\,{f})" for f in frames)
    vf = (f"fps={FPS}," if fps else "") + f"select='{expr}'" + (src_vf(path) if path == "src/raw.mp4" else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-vsync", "0", "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                         capture_output=True).stdout
    return {f: np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3], np.uint8).reshape(H, W, 3) for i, f in enumerate(frames)}
def zoom(a, z):
    import cv2
    if abs(z - 1) < 1e-4: return a
    zw, zh = int(round(W * z)), int(round(H * z)); big = cv2.resize(a, (zw, zh)); x0 = (zw - W) // 2; y0 = int((zh - H) * 0.35)
    return big[y0:y0 + H, x0:x0 + W]
_det = None
def eyes(img_bgr, wide=1.25, tall=0.55):
    import cv2
    global _det
    if _det is None: _det = cv2.FaceDetectorYN.create(f"{MODELS}/face_detection_yunet_2023mar.onnx", "", (540, 960), 0.6, 0.3, 5000)
    _, f = _det.detect(cv2.resize(img_bgr, (540, 960)))
    if f is None: return img_bgr[600:800, 290:790]
    f = max(f, key=lambda r: r[2] * r[3]) * 2; cx, cy = (f[4] + f[6]) / 2, (f[5] + f[7]) / 2; d = abs(f[6] - f[4])
    return img_bgr[max(0, int(cy - tall * d)):int(cy + tall * d), max(0, int(cx - wide * d)):int(cx + wide * d)]
def edl(): return json.load(open("work/edl.json"))
def sheet(tiles, cols, tw, th, path, pad=6):
    rows = (len(tiles) + cols - 1) // cols; S = Image.new("RGB", (cols * (tw + pad), rows * (th + 20)), "white")
    for i, (im, label) in enumerate(tiles):
        x, y = (i % cols) * (tw + pad), (i // cols) * (th + 20); S.paste(im.resize((tw, th)), (x, y + 18))
        ImageDraw.Draw(S).text((x + 2, y + 3), label, fill="black")
    S.save(path, quality=85); print(path, len(tiles))
def energy_runs(y, sr, thr, min_s):
    hop, win = sr // 200, sr // 50
    en = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + win] ** 2)) + 1e-9) for i in range(0, len(y) - win, hop)])
    low = en < thr; runs = []; i = 0
    while i < len(low):
        if low[i]:
            j = i
            while j < len(low) and low[j]: j += 1
            if (j - i) * 0.005 >= min_s: runs.append((i * 0.005, j * 0.005))
            i = j
        else: i += 1
    return runs

if CMD in ("edges", "line"):
    import soundfile as sf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    a, sr = sf.read("src/audio.wav", dtype="float32")
    CJ = json.load(open("work/cuts.json")) if os.path.exists("work/cuts.json") else dict(thr=noise_floor(a, sr) + 17, lines=[])
    THR = CJ["thr"]; LS = CJ["lines"]
    def energy(t0, t1):
        hop, win = sr // 200, sr // 50; i0, i1 = int(t0 * sr), int(t1 * sr); r = range(i0, i1 - win, hop)
        return np.array([(i + win / 2) / sr for i in r]), np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + win] ** 2)) + 1e-9) for i in r])
if CMD == "edges":
    mode = ARGS[0]; items = []
    for r in LS:
        if mode == "start": items.append((r["piece"], r["start"] - 0.35, r["start"] + 0.45, [r["start"]], []))
        elif mode == "end": items.append((r["piece"], r["end"] - 0.55, r["end"] + 0.30, [r["end"]], []))
        else: items += [(r["piece"], g[0] - 0.4, g[1] + 0.4, [g[0], g[1]], [g]) for g in r["gaps"]]
    n = len(items); cols = 3; rows = (n + cols - 1) // cols; fig = plt.figure(figsize=(7.2 * cols, 3.6 * rows))
    for q, (pi, t0, t1, marks, gaps) in enumerate(items):
        X, Y = (q % cols) / cols + 0.02, 1 - (q // cols + 1) / rows
        ax1 = fig.add_axes([X, Y + 0.5 / rows, 1 / cols - 0.03, 0.42 / rows]); ax2 = fig.add_axes([X, Y + 0.06 / rows, 1 / cols - 0.03, 0.42 / rows], sharex=ax1)
        ax1.specgram(a[int(t0 * sr):int(t1 * sr)], NFFT=512, Fs=sr, noverlap=480, xextent=(t0, t1), cmap="magma", vmin=-130)
        ax1.set_ylim(0, 8000); ax1.set_title(f"P{pi:02d}  {t0:.2f}-{t1:.2f}", fontsize=9); ax1.tick_params(labelbottom=False, labelsize=7)
        ts, es = energy(t0, t1); ax2.plot(ts, es, lw=1); ax2.axhline(THR, c="r", ls=":"); ax2.set_ylim(THR - 20, max(es.max(), THR) + 3)
        for v in marks: ax1.axvline(v, c="cyan", lw=1.5); ax2.axvline(v, c="red", lw=1.2)
        for g in gaps: ax2.axvspan(g[0], g[1], color="cyan", alpha=0.3)
        ax2.set_xlim(t0, t1); ax2.set_xticks(np.arange(np.ceil(t0 * 10) / 10, t1, 0.1)); ax2.tick_params(labelsize=7); ax2.grid(alpha=0.3)
    plt.savefig(f"work/qc_edges_{mode}.png", dpi=62); print(f"work/qc_edges_{mode}.png", n)

elif CMD == "line":
    vp = np.load("work/vadprob.npy"); gz = np.load("work/gaze.npy"); pi = int(ARGS[0]); s, e, text, opt = J.P[pi]
    t0, t1 = (float(ARGS[1]), float(ARGS[2])) if len(ARGS) > 2 else (s - 0.35, e + 0.35)
    fig, ax = plt.subplots(4, 1, figsize=(22, 11), sharex=True, gridspec_kw=dict(height_ratios=[3, 2, 1, 1]))
    ax[0].specgram(a[int(t0 * sr):int(t1 * sr)], NFFT=512, Fs=sr, noverlap=448, xextent=(t0, t1), cmap="magma", vmin=-130)
    ax[0].set_ylim(0, 8000); ax[0].set_title(f"P{pi:02d}  {text}", fontsize=10)
    ts, es = energy(t0, t1); ax[1].plot(ts, es, lw=1); ax[1].axhline(THR, c="r", ls=":"); ax[1].set_ylim(THR - 22, es.max() + 3)
    m = (vp[:, 0] >= t0) & (vp[:, 0] <= t1); ax[2].plot(vp[m, 0], vp[m, 1], lw=1); ax[2].set_ylim(-0.05, 1.05); ax[2].axhline(0.9, c="r", ls=":")
    fr = np.arange(int(t0 * FPS), int(t1 * FPS) + 1); fr = fr[fr < len(gz)]; med = float(np.nanmedian(gz[:, 1]))
    ax[3].plot(fr / FPS, gz[fr, 1], ".-", lw=1, ms=3); [ax[3].axhline(med + d, c="r", ls=":") for d in (-0.12, 0.12)]; ax[3].set_ylim(med - 0.4, med + 0.4)
    cj = next((r for r in LS if r["piece"] == pi), dict(segs=[], gaps=[]))      # segments appear once cuts.py has run
    for k in range(4):
        for s0, s1 in cj["segs"]: ax[k].axvline(s0, c="lime", lw=1.2); ax[k].axvline(s1, c="red", lw=1.2)
        for g in cj["gaps"]: ax[k].axvspan(g[0], g[1], color="cyan", alpha=0.25)
        ax[k].grid(which="both", axis="x", alpha=0.3)
    ax[3].set_xticks(np.arange(np.ceil(t0 * 2) / 2, t1, 0.5) if t1 - t0 > 3 else np.arange(np.ceil(t0 * 10) / 10, t1, 0.1)); ax[3].set_xlim(t0, t1)
    plt.tight_layout(); plt.savefig(f"work/qc_line_{pi:02d}.png", dpi=72); print(f"work/qc_line_{pi:02d}.png")

elif CMD in ("cuts", "pauses"):
    import soundfile as sf                                    # the cut voice before the voice chain (sample-aligned with the final)
    E = edl(); vmap = E["vmap"]; y, sr = sf.read("work/voice_raw.wav", dtype="float32"); y = y.mean(1)
    runs = energy_runs(y, sr, json.load(open("work/cuts.json"))["thr"] + 1.0, 0.10)
    print("pauses >= 100 ms left in the edit:", ", ".join(f"{a_:.2f}-{b:.2f} ({b - a_:.2f})" for a_, b in runs) or "none")
    if CMD == "pauses": raise SystemExit
    cuts = [k for k in range(1, len(vmap)) if vmap[k][2] != vmap[k - 1][2]]
    want = {k + d: vmap[k + d][0] for k in cuts for d in (-2, -1, 0, 1) if 0 <= k + d < len(vmap)}
    fr = grab("src/raw.mp4", want.values()); tiles = []
    for c in cuts:
        for d in (-2, -1, 0, 1):
            k = c + d
            if k in want: tiles.append((Image.fromarray(zoom(fr[want[k]], vmap[k][1])), f"{'|' if d == 0 else ''}{k / FPS:.2f}s S{vmap[k][2]}"))
    sheet(tiles, 12, 135, 240, "work/qc_cuts.jpg")

elif CMD == "eyes":
    import cv2
    E = edl(); vmap = E["vmap"]; cuts = [k for k in range(1, len(vmap)) if vmap[k][2] != vmap[k - 1][2]]; B, A = 3, 6
    ks = [[c + d for d in range(-B, A) if 0 <= c + d < len(vmap)] for c in cuts]
    fr = grab("src/raw.mp4", {vmap[k][0] for r in ks for k in r}, "bgr24"); cw, ch = 176, 78
    S = Image.new("RGB", ((B + A) * cw + 158, len(cuts) * (ch + 4)), "white"); d = ImageDraw.Draw(S)
    for r, (c, row) in enumerate(zip(cuts, ks)):
        d.text((4, r * (ch + 4) + 30), f"{c / FPS:6.2f}s S{vmap[c][2]:02d}", fill="black")
        for k in row:
            x = 150 + (k - c + B) * cw + (8 if k >= c else 0)
            S.paste(Image.fromarray(cv2.cvtColor(eyes(fr[vmap[k][0]]), cv2.COLOR_BGR2RGB)).resize((cw, ch)), (x, r * (ch + 4)))
            d.text((x + 3, r * (ch + 4) + 2), f"{vmap[k][0] / FPS:.2f}", fill="yellow")
    S.save("work/qc_eyes.jpg", quality=85); print("work/qc_eyes.jpg  (gap = the cut; yellow = source second)", len(cuts))

elif CMD == "eyesat":
    import cv2
    rng = [(x.split(":")[0], float(x.split(":")[1]), float(x.split(":")[2])) for x in ARGS]
    fr = grab("src/raw.mp4", {f for _, t0, t1 in rng for f in range(int(round(t0 * FPS)), int(round(t1 * FPS)) + 1)}, "bgr24")
    cw, ch = int(os.environ.get("CW", "220")), int(os.environ.get("CH", "90")); cols = max(int(round((t1 - t0) * FPS)) + 1 for _, t0, t1 in rng)
    S = Image.new("RGB", (60 + cols * cw, len(rng) * (ch + 4)), "white"); d = ImageDraw.Draw(S)
    for r, (lab, t0, t1) in enumerate(rng):
        d.text((4, r * (ch + 4) + 38), lab, fill="black")
        for n, f in enumerate(range(int(round(t0 * FPS)), int(round(t1 * FPS)) + 1)):
            S.paste(Image.fromarray(cv2.cvtColor(eyes(fr[f], 1.1, 0.45), cv2.COLOR_BGR2RGB)).resize((cw, ch)), (60 + n * cw, r * (ch + 4)))
            d.text((60 + n * cw + 3, r * (ch + 4) + 2), f"{f / FPS:.3f}", fill="yellow")
    S.save("work/qc_eyesat.jpg", quality=88); print("work/qc_eyesat.jpg")

elif CMD == "gaze":
    E = edl(); vmap = E["vmap"]; gz = np.load("work/gaze.npy"); med = float(np.nanmedian(gz[:, 1])); bad = []
    for k, (src, z, sg) in enumerate(vmap):
        yv = gz[min(src, len(gz) - 1), 1]
        if np.isnan(yv) or abs(yv - med) > 0.12: bad.append(k)
    runs = []
    for k in bad:
        if runs and k == runs[-1][1] + 1: runs[-1][1] = k
        else: runs.append([k, k])
    print(f"median yaw {med:+.3f}; frames off-axis (> 0.12 or no face): {len(bad)}")
    for k0, k1 in runs: print(f"   out {k0 / FPS:6.2f}-{(k1 + 1) / FPS:6.2f}s  src {vmap[k0][0] / FPS:7.2f}s  seg {vmap[k0][2]}  ({k1 - k0 + 1} frames)")

elif CMD == "silhouette":
    from rembg import remove, new_session
    E = edl(); vmap = E["vmap"]; ks = [int(round(float(t) * FPS)) for t in ARGS[0].split(",")]
    fr = grab("src/raw.mp4", [vmap[k][0] for k in ks]); sess = new_session("u2net_human_seg"); tiles = []
    places = []
    for sp in J.SPEC:
        if "place" in sp and sp["place"] not in places: places.append(sp["place"])
    for k in ks:
        img = zoom(fr[vmap[k][0]], vmap[k][1]); m = np.asarray(remove(Image.fromarray(img), session=sess, only_mask=True), dtype=np.float32) / 255
        tint = (img * (1 - 0.45 * m[..., None]) + np.array([255, 0, 0]) * 0.45 * m[..., None]).astype(np.uint8)
        im = Image.fromarray(tint); d = ImageDraw.Draw(im)
        for i, P in enumerate(places):
            x0, x1 = P["cx"] - P["maxw"] / 2, P["cx"] + P["maxw"] / 2; d.rectangle([x0, P["top"], x1, P["top"] + P["maxh"]], outline=(255, 255, 0), width=5)
            d.text((x0 + 10, P["top"] + 4), str(i), fill=(255, 255, 0), font=ImageFont.truetype(BRIC, 64))
        tiles.append((im, f"{k / FPS:.2f}s"))
    sheet(tiles, min(6, len(tiles)), 270, 480, "work/qc_silhouette.jpg"); print("yellow = place max boxes, numbered in SPEC order of first use")

elif CMD in ("asr", "frames"):
    path = f"out/{J.OUT_NAME}.mp4"
    if CMD == "asr":
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "work/final16.wav"], check=True)
        import soundfile as sf; a, sr = sf.read("work/final16.wav", dtype="float32")
    if CMD == "asr":
        E = edl(); rec = whisper("turbo"); norm = lambda s: re.sub(r"[^\wàèéíïòóúüç·]", " ", s.lower()).split()
        for p in E["pieces"]:
            hyp = transcribe(rec, a, sr, p["out0"] / FPS, p["out1"] / FPS); r = difflib.SequenceMatcher(a=norm(p["text"]), b=norm(hyp)).ratio()
            print(f"{'  ' if r > 0.9 else '>>'} P{p['i']:02d} {r:.2f}\n     script: {p['text']}\n     heard:  {hyp}")
        print(">> = check by ear-reading: missing, doubled or wrong words (Whisper still 'hears' clipped word endings)")
    else:
        ts = [float(t) for t in ARGS[0].split(",")]; fr = grab(path, [int(round(t * FPS)) for t in ts], fps=False)
        sheet([(Image.fromarray(fr[int(round(t * FPS))]), f"{t:.2f}s") for t in ts], min(6, len(ts)), 270, 480, "work/qc_frames.jpg")
else: raise SystemExit(__doc__)
