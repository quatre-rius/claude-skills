"""Renderer.  reel render MODE [args]      (run from the job folder; reads work/edl.json + job.py)
headtop            measure the head top under every title -> work/title_layout.json (run after every build)
stills K,K,...     composed frames (frame numbers, or seconds with an 's': 12.5s) -> work/stills.jpg (FULL=1: full-size too)
preview T0 T1      composed clip with voice, output seconds -> work/preview.mp4
card               end-card stills -> work/card_*.jpg
body               every frame, in 300-frame chunks -> work/chunks/ (after a crash, rerun: finished chunks of an unchanged edit
                   are kept; if job.py, the cards, the build or headtop changed, it starts over by itself)
tail               iris wipe over the last WIPE_FRAMES frames + 84 end-card frames -> work/tail.mp4
final              concat + voice -> work/<name>-master.mp4, out/<name>.mp4 (2-pass, about 28 MB; TARGET_MB=N changes it), out/<name>.srt
Layers, back to front: zoomed camera frame -> titles + panels (behind the person: person mask on top) -> brand bug -> subtitles."""
import json, subprocess, sys, os, math, glob, hashlib, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import panels

MODE = sys.argv[1]; ARGS = sys.argv[2:]
J = job(); OUT_NAME = J.OUT_NAME
E = json.load(open("work/edl.json"))
pieces, groups, titles, TOTAL = E["pieces"], E["groups"], E["titles"], E["total"]
K = TOTAL - E["wipe_frame"]; BODY_N = TOTAL - K
if MODE in ("body", "stills", "preview"): panels.resolve(E, J.SPEC)       # needs the card images (reel cards)
END_FRAMES = 84
SUB_Y = 1460                             # caption centre line (lower third, clear of the Reels UI)
TITLE_TOP_LIMIT = 268                    # below the brand bug, inside the Reels safe area
vmap = [tuple(v) for v in E["vmap"]]; assert len(vmap) == TOTAL

_fc = {}
def bric(size, wght=800):
    k = ("b", size, wght)
    if k not in _fc:
        _fc[k] = font(BRIC, size, wght)
    return _fc[k]
def mono(size):
    k = ("m", size)
    if k not in _fc: _fc[k] = font(MONO, size, 700)
    return _fc[k]
def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_in_out(x): x = min(1, max(0, x)); return 3 * x * x - 2 * x * x * x
def ease_out_back(x, s=1.5): x = min(1, max(0, x)); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

def zoom_frame(arr, z):
    if abs(z - 1) < 1e-4: return arr
    zw, zh = int(round(W * z)), int(round(H * z)); big = cv2.resize(arr, (zw, zh), interpolation=cv2.INTER_CUBIC)
    x0 = (zw - W) // 2; y0 = int((zh - H) * 0.35); return big[y0:y0 + H, x0:x0 + W]

SRC_VF = src_vf()
def decode(src_frames, grade=",eq=contrast=1.06:saturation=1.12:brightness=0.01,unsharp=5:5:0.4:5:5:0.0"):
    """RGB arrays for source-frame indices in OUTPUT order. One forward pass per strictly increasing run (the raw clip is
    VFR: always fps=30 first); a take used out of recording order just starts a new pass."""
    runs, cur = [], []
    for n in src_frames:
        if cur and n <= cur[-1]: runs.append(cur); cur = []
        cur.append(n)
    if cur: runs.append(cur)
    for run in runs: yield from _decode_run(run, grade)
def _decode_run(src_frames, grade):
    runs = []; s = prev = None
    for n in src_frames:
        if s is None: s = prev = n
        elif n == prev + 1: prev = n
        else: runs.append((s, prev)); s = prev = n
    runs.append((s, prev)); expr = "+".join(f"between(n\\,{a}\\,{b})" for a, b in runs)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "src/raw.mp4", "-vf", f"fps={FPS},select='{expr}'{SRC_VF}{grade}", "-vsync", "0",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    sz = W * H * 3
    for _ in src_frames:
        b = pr.stdout.read(sz)
        if len(b) < sz: raise SystemExit("decoder ran short")
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.kill(); pr.wait()

_sess = None
def mask_of(arr):
    """person matte (u2net_human_seg); detached blobs dropped (a wall lamp gets picked up otherwise)"""
    global _sess
    from rembg import remove, new_session
    if _sess is None: _sess = new_session("u2net_human_seg")
    m = np.asarray(remove(Image.fromarray(arr), session=_sess, only_mask=True, post_process_mask=True), dtype=np.float32) / 255.0
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.35).astype(np.uint8), connectivity=8)
    if n > 2:
        areas = st[1:, cv2.CC_STAT_AREA]; keep = np.zeros(n, np.uint8); keep[1:] = areas >= 0.15 * areas.max()
        m = m * cv2.dilate(keep[lab], np.ones((9, 9), np.uint8))
    return m
def head_top(m):
    rows = np.where((m[:, int(W * 0.25):int(W * 0.75)] > 0.5).mean(axis=1) > 0.04)[0]
    return int(rows[0]) if len(rows) else H // 3

# ---------------------------------------------------------------- titles behind the head
AST = logo_image()
def layout_title(t, top_head):
    """biggest size whose block fits between TITLE_TOP_LIMIT and the hair (last line overlaps the hair by 18% of its height)"""
    lines = t["lines"]; kick = t["kicker"]; got = None
    for size in range(240, 60, -4):
        fonts = [bric(size if len(lines) == 1 else int(size * 0.86)) for _ in lines]
        if max(f.getlength(txt) for f, (txt, _) in zip(fonts, lines)) > 960: continue
        boxes = [f.getbbox(txt, anchor="ls") for f, (txt, _) in zip(fonts, lines)]
        hs = [b[3] - b[1] for b in boxes]; gap = int(0.14 * fonts[0].size); kick_h = 66 if kick else 0
        block = kick_h + sum(hs) + gap * (len(lines) - 1); bottom = top_head + int(0.18 * hs[-1])
        got = (fonts, boxes, hs, gap, kick_h, block, bottom)
        if bottom - block >= TITLE_TOP_LIMIT: break
    if got is None: raise SystemExit(f"title {lines} never fits 960 px: shorten it")
    fonts, boxes, hs, gap, kick_h, block, bottom = got
    top = max(TITLE_TOP_LIMIT, bottom - block); items = []; y = top
    if kick: items.append(("kick", kick, y)); y += kick_h
    for f, (txt, col), b, h in zip(fonts, lines, boxes, hs):
        items.append(("line", (txt, col, 0, f.size), y - b[1])); y += h + gap
    return dict(items=items, top=top, bottom=y - gap, cy=(top + y - gap) / 2, size=fonts[0].size)

def draw_title(t, L, now):
    age = now - t["s"]; left = t["e"] - now
    if age < 0 or left < 0: return None
    sc = 0.6 + 0.4 * ease_out_back(age / 0.28); al = ease_out(age / 0.12)
    if left < 0.18: al *= left / 0.18; sc *= 1 + 0.04 * (1 - left / 0.18)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for kind, val, y in L["items"]:
        if kind == "kick":
            f = mono(30); tracking = 5; aw = 28; tw = sum(f.getlength(ch) for ch in val) + tracking * (len(val) - 1)
            pw = aw + 12 + tw + 44; x = W / 2 - pw / 2
            d.rounded_rectangle([x, y, x + pw, y + 50], radius=25, fill=C["paper"] + (240,))
            a = AST.resize((aw, aw), Image.LANCZOS); lay.paste(a, (int(x + 22), int(y + 11)), a); x += 22 + aw + 12
            for ch in val: d.text((x, y + 26), ch, font=f, fill=C["ink"] + (255,), anchor="lm"); x += f.getlength(ch) + tracking
        else:
            txt, col, _, size = val; d.text((W / 2, y), txt, font=bric(size), fill=C[col] + (255,), anchor="ms")
    if abs(sc - 1) > 1e-3:
        cy = L["cy"]; nw, nh = int(W * sc), int(H * sc); small = lay.resize((nw, nh), Image.BILINEAR)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(small, (int(W / 2 - nw / 2), int(cy - cy * sc)), small)
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    return lay

# ---------------------------------------------------------------- brand bug + subtitles
AST46 = AST.resize((46, 46), Image.LANCZOS)
def draw_bug(img, d):
    if not HANDLE: return
    w = 46 + 16 + mono(28).getlength(HANDLE) + 30
    d.rounded_rectangle([54, 170, 54 + 12 + w, 236], radius=33, fill=C["paper"] + (235,))
    img.paste(AST46, (66, 180), AST46)
    d.text((66 + 46 + 14, 203), HANDLE, font=mono(28), fill=C["ink"] + (255,), anchor="lm")

def draw_subs(d, now):
    """one group at a time, the spoken word in the accent colour and a touch bigger"""
    g = next((g for g in groups if g["s"] <= now < g["e"]), None)
    if not g: return
    ws = [w["w"] for w in g["words"]]
    cur = next((i for i, w in enumerate(g["words"]) if w["s"] - 0.03 <= now < w["e"]), None)
    if cur is None: cur = len(ws) - 1 if now >= g["words"][-1]["e"] else 0
    for size in (68, 62, 56, 50):
        f, fs = bric(size), bric(size + 4); sp = f.getlength(" ")
        widths = [(fs if i == cur else f).getlength(w) for i, w in enumerate(ws)]; total = sum(widths) + sp * (len(ws) - 1)
        if total <= 840: break
    px, py = 32, 18; x0 = W / 2 - total / 2; hh = size * 0.68; y = 1500 if panels.front_active(now) else SUB_Y
    d.rounded_rectangle([x0 - px, y - hh - py, x0 + total + px, y + hh + py], radius=26, fill=C["ink"] + (225,))
    x = x0
    for i, w in enumerate(ws):
        d.text((x, y), w, font=(fs if i == cur else f), fill=(C["accent"] if i == cur else C["paper"]) + (255,), anchor="lm")
        x += widths[i] + sp

def hide_rects(out, m, rects, z, feather=10, edge=8):
    """job.HIDE: source-frame rectangles (x0, y0, x1, y1) of a fixed object on the wall behind the titles (a lamp) painted over
    with the wall itself: per row, a blend from the wall just left of the box to the wall just right, plus the grain of the
    strip to its left; feathered edges; always BEHIND the person (the person matte m is laid back on top)."""
    zw, zh = int(round(W * z)), int(round(H * z)); ox, oy = (zw - W) // 2, int((zh - H) * 0.35)
    f = out.astype(np.float32); fill = f.copy(); alpha = np.zeros((H, W), np.float32)
    for (x0, y0, x1, y1) in rects:
        x0, x1 = int(x0 * z - ox), int(x1 * z - ox); y0, y1 = int(y0 * z - oy), int(y1 * z - oy); w = x1 - x0
        L = cv2.GaussianBlur(f[y0:y1, x0 - edge:x0], (0, 0), 3).mean(axis=1, keepdims=True)
        Rt = cv2.GaussianBlur(f[y0:y1, x1:x1 + edge], (0, 0), 3).mean(axis=1, keepdims=True)
        t = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]; strip = f[y0:y1, x0 - w:x0][:, ::-1]
        fill[y0:y1, x0:x1] = L * (1 - t) + Rt * t + (strip - cv2.GaussianBlur(strip, (0, 0), 4)) * 0.7
        alpha[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = 1
    a = (cv2.GaussianBlur(alpha, (0, 0), feather / 3) * (1 - m))[..., None]
    return np.clip(out * (1 - a) + fill * a + 0.5, 0, 255).astype(np.uint8)

def compose_frame(k, arr, LAY, state):
    now = (k + 0.5) / FPS; arr = zoom_frame(arr, vmap[k][1]); cache = {}
    def get_mask():
        if "m" not in cache:
            m = mask_of(arr)
            if state.get("prev_k") == k - 1 and vmap[k - 1][2] == vmap[k][2]: m = 0.7 * m + 0.3 * state["prev_m"]   # never across a cut
            state["prev_m"], state["prev_k"] = m, k; cache["m"] = cv2.GaussianBlur(m, (0, 0), 1.4)
        return cache["m"]
    out = np.array(arr)
    if J.HIDE: out = hide_rects(out, get_mask(), J.HIDE, vmap[k][1])        # a wall object behind the titles, painted out
    ti = next((i for i, t in enumerate(titles) if t["s"] <= now < t["e"]), None)
    if ti is not None:
        lay = draw_title(titles[ti], LAY[ti], now)
        if lay is not None:
            la = np.asarray(lay, dtype=np.float32) / 255.0
            out = panels.composite(out, np.dstack([la[..., :3] * la[..., 3:4], la[..., 3:4]]), get_mask())
    out, _ = panels.apply(out, now, get_mask)
    frame = Image.fromarray(out).convert("RGBA"); ba = panels.bug_alpha(now)       # the bug steps aside for the panels
    if ba > 0.02:
        bug = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_bug(bug, ImageDraw.Draw(bug))
        if ba < 0.99: bug.putalpha(bug.getchannel("A").point(lambda v: int(v * ba)))
        frame = Image.alpha_composite(frame, bug)
    draw_subs(ImageDraw.Draw(frame), now)
    return np.asarray(frame.convert("RGB"))

def encoder(path, crf=16):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
                             "-profile:v", "high", "-level", "4.1", "-video_track_timescale", "15360", path], stdin=subprocess.PIPE)
def lay(): return json.load(open("work/title_layout.json"))

# ---------------------------------------------------------------- end card
def wrap(text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
def card(k):
    """accent-colour card: kicker with the brand mark, big left-aligned question, optional tools line, wordmark + url"""
    p = k / FPS; img = Image.new("RGBA", (W, H), C["accent"] + (255,)); d = ImageDraw.Draw(img)
    a3 = ease_out((p - 0.15) / 0.5)
    if a3 > 0:                                                   # big faint turning brand mark
        tint = tuple(int(c + (255 - c) * 0.16) for c in C["accent"])
        ast = AST.resize((980, 980), Image.LANCZOS).rotate(-p * 8, resample=Image.BICUBIC)
        solid = Image.new("RGBA", ast.size, tint + (255,)); solid.putalpha(ast.getchannel("A").point(lambda v: int(v * a3)))
        img.alpha_composite(solid, (W - 640, 760))
    u = ease_out(p / 0.55); cx, cy, r = W + 40 + int(260 * (1 - u)), 200 - int(260 * (1 - u)), 400
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C["accent2"] + (255,))
    u2 = ease_out((p - 0.08) / 0.55); cx, cy, r = -160 - int(300 * (1 - u2)), H + 120 + int(300 * (1 - u2)), 560
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C["ink"] + (255,))
    X = 84; ak = ease_out((p - 0.12) / 0.3)
    if ak > 0:
        f = mono(34); x = X; y = 640 + int(20 * (1 - ak)); col = C["paper"] + (int(255 * ak),)
        pw = Image.new("RGBA", (34, 34), C["paper"] + (255,)); pw.putalpha(AST.resize((34, 34), Image.LANCZOS).getchannel("A").point(lambda v: int(v * ak)))
        img.paste(pw, (x, y - 17), pw); x += 34 + 18
        for ch in J.CARD_KICKER: d.text((x, y), ch, font=f, fill=col, anchor="lm"); x += f.getlength(ch) + 7
    ft = bric(150); lines = wrap(J.CARD_TITLE, ft, W - 2 * X)
    while len(lines) > 3 or max(ft.getlength(l) for l in lines) > W - 2 * X: ft = bric(ft.size - 8); lines = wrap(J.CARD_TITLE, ft, W - 2 * X)
    y = 720; lh = int(ft.size * 0.98)
    for i, line in enumerate(lines):
        al = ease_out((p - 0.2 - 0.08 * i) / 0.35)
        if al > 0: d.text((X, y + lh * (i + 1) + int(40 * (1 - al))), line, font=ft, fill=C["paper"] + (int(255 * al),), anchor="ls")
    at = ease_out((p - 0.5) / 0.35)
    if at > 0 and J.CARD_TOOLS:
        d.text((X, y + lh * len(lines) + 115 + int(16 * (1 - at))), J.CARD_TOOLS, font=bric(50, 600), fill=C["ink"] + (int(255 * at),), anchor="ls")
    af = ease_out((p - 0.65) / 0.35)
    if af > 0:
        d.text((X, 1430), NAME, font=bric(64, 800), fill=C["paper"] + (int(255 * af),), anchor="ls")
        d.text((X, 1490), HANDLE, font=mono(32), fill=C["paper"] + (int(255 * af),), anchor="ls")
    return img.convert("RGB")

# ======================================================================
if MODE == "headtop":
    want = sorted(((k, ti) for ti, t in enumerate(titles) for k in range(int(t["s"] * FPS), min(TOTAL - 1, int(t["e"] * FPS)) + 1, 3)),
                  key=lambda x: vmap[x[0]][0])
    tops = {i: [] for i in range(len(titles))}
    for (k, ti), arr in zip(want, decode([vmap[k][0] for k, _ in want])): tops[ti].append(head_top(mask_of(zoom_frame(arr, vmap[k][1]))))
    res = []
    for ti, t in enumerate(titles):
        top = int(np.percentile(tops[ti], 5)) - 6; L = layout_title(t, top); res.append(L)
        print(f"title {ti} {t['lines'][0][0]!r}: head top p5 {top} -> block {L['top']}-{L['bottom']} size {L['size']}")
    json.dump(res, open("work/title_layout.json", "w"))

elif MODE == "body":
    LAY = lay(); CH = 300; h = hashlib.sha1()                 # what the picture depends on: a changed edit starts over
    for f in ["work/edl.json", "work/title_layout.json", "job.py"] + sorted(glob.glob("caps/*.jpg")): h.update(f.encode() + open(f, "rb").read())
    stamp = h.hexdigest()
    if os.path.exists("work/chunks/stamp") and open("work/chunks/stamp").read() != stamp:
        print("the edit changed since the last render: starting over", flush=True); shutil.rmtree("work/chunks")
    os.makedirs("work/chunks", exist_ok=True); open("work/chunks/stamp", "w").write(stamp)
    for c0 in range(0, TOTAL, CH):
        c1 = min(TOTAL, c0 + CH); tag = f"work/chunks/body_{c0:05d}"
        if os.path.exists(tag + ".done"): continue
        enc = encoder(tag + ".mp4") if c0 < BODY_N else None; tail = []; state = {}
        for k, arr in zip(range(c0, c1), decode([vmap[k][0] for k in range(c0, c1)])):
            rgb = compose_frame(k, arr, LAY, state)
            if k < BODY_N: enc.stdin.write(rgb.tobytes())
            else: tail.append(rgb.copy())
            if k % 60 == 0: print(f"frame {k}/{TOTAL}", flush=True)
        if enc: enc.stdin.close(); enc.wait()
        if tail: np.save(f"work/chunks/tail_{c0:05d}.npy", np.stack(tail))
        open(tag + ".done", "w").write("ok"); print("chunk done", c0, flush=True)
    print("body done")

elif MODE == "card":
    for k in (0, 10, 20, 40, END_FRAMES - 1): card(k).resize((540, 960)).save(f"work/card_{k:03d}.jpg", quality=88)
    print("card stills: work/card_*.jpg")

elif MODE == "tail":
    tailf = np.concatenate([np.load(p) for p in sorted(glob.glob("work/chunks/tail_*.npy"))]); assert len(tailf) == K, (len(tailf), K)
    enc = encoder("work/tail.mp4"); Rmax = math.hypot(W, H) * 0.62; first = card(0).convert("RGBA")
    for k in range(K):                                          # iris wipe from the speaker into the card
        u = ease_in_out((k + 1) / K); fr = Image.fromarray(tailf[k]).convert("RGBA"); m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([W / 2 - Rmax * u, 690 - Rmax * u, W / 2 + Rmax * u, 690 + Rmax * u], fill=255)
        enc.stdin.write(np.asarray(Image.composite(first, fr, m.filter(ImageFilter.GaussianBlur(2))).convert("RGB")).tobytes())
    for k in range(END_FRAMES): enc.stdin.write(np.asarray(card(k)).tobytes())
    enc.stdin.close(); enc.wait(); print("tail done")

elif MODE == "final":
    with open("work/concat.txt", "w") as f:
        for p in sorted(glob.glob("work/chunks/body_*.mp4")): f.write(f"file '{os.path.relpath(p, 'work')}'\n")
        f.write("file 'tail.mp4'\n")
    dur = (TOTAL + END_FRAMES) / FPS; os.makedirs("out", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "work/concat.txt", "-i", "work/voice.wav",
                    "-filter_complex", f"[1:a]apad=whole_dur={dur:.4f}[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{dur:.4f}", "-movflags", "+faststart",
                    f"work/{OUT_NAME}-master.mp4"], check=True)
    vb = min(12_000_000, int(float(os.environ.get("TARGET_MB", "28.0")) * 8e6 / dur - 175_000))       # decimal MB: small enough to send and upload easily
    for pas in (1, 2):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", f"work/{OUT_NAME}-master.mp4", "-c:v", "libx264", "-preset", "slow", "-b:v", str(vb),
               "-pass", str(pas), "-passlogfile", "work/x264pass", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-r", str(FPS), "-g", "60"]
        cmd += ["-an", "-f", "mp4", "/dev/null"] if pas == 1 else ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"out/{OUT_NAME}.mp4"]
        subprocess.run(cmd, check=True)
    def ts(x): return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}".replace(".", ",")
    with open(f"out/{OUT_NAME}.srt", "w") as f:
        for i, g in enumerate(groups, 1): f.write(f"{i}\n{ts(max(0, g['s']))} --> {ts(g['e'])}\n{' '.join(w['w'] for w in g['words'])}\n\n")
    print(f"final: out/{OUT_NAME}.mp4 {os.path.getsize(f'out/{OUT_NAME}.mp4') / 1e6:.2f} MB, {dur:.2f} s")

elif MODE == "stills":
    LAY = lay(); ks = sorted(int(round(float(x[:-1]) * FPS)) if x.endswith("s") else int(x) for x in ARGS[0].split(","))
    out = []
    for k, arr in zip(ks, decode([vmap[k][0] for k in ks])):
        fr = compose_frame(k, arr, LAY, {}); out.append(Image.fromarray(fr).resize((360, 640)))
        if os.environ.get("FULL"): Image.fromarray(fr).save(f"work/still_{k:05d}.jpg", quality=92)
    S = Image.new("RGB", (360 * len(out), 640), "white")
    for i, im in enumerate(out): S.paste(im, (360 * i, 0)); ImageDraw.Draw(S).text((360 * i + 6, 6), f"{ks[i]} ({ks[i] / FPS:.2f}s)", fill="yellow")
    S.save("work/stills.jpg", quality=85); print("work/stills.jpg", ks)

elif MODE == "preview":
    LAY = lay(); k0, k1 = int(float(ARGS[0]) * FPS), min(TOTAL, int(float(ARGS[1]) * FPS))
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", f"{k0 / FPS:.4f}", "-t", f"{(k1 - k0) / FPS:.4f}", "-i", "work/voice.wav", "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                            "-shortest", "-movflags", "+faststart", "work/preview.mp4"], stdin=subprocess.PIPE)
    state = {}
    for k, arr in zip(range(k0, k1), decode([vmap[k][0] for k in range(k0, k1)])): enc.stdin.write(compose_frame(k, arr, LAY, state).tobytes())
    enc.stdin.close(); enc.wait(); print("work/preview.mp4")
else: raise SystemExit(__doc__)
