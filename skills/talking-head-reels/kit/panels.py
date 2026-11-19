"""Floating 'spatial UI' for the reels: glass windows in 3D perspective that float in the room BEHIND the speaker
(composited under the person mask), a cursor with click ripples, and a 'token' (message pill) that travels between cards.
The plan lives in job.SPEC; every time is a word anchor (line, word | "^" | "$" | "@j", offset seconds):
  "^"  first word of the line (never before its picture cut)     "$"  the next line's picture cut
  "@j" picture cut of segment j of the line                      "text" first word containing it (snapped to its picture cut)
Insert kinds:
  window: dict(place=dict(cx, top, maxw, maxh), ry=deg, t0=anchor, t1=anchor, shots=[dict(t=anchor, img="caps name",
          a=(x0,y0,x1,y1) crop at shot start (default whole card), b=crop at next shot (slow pan/zoom; default a),
          cursor=[(dt, x, y, click), ...] in card px, blur=[(x0,y0,x1,y1), ...] names to hide), ...], front=False)
          one(place, ry, t0, t1, "caps name") is the single-shot shorthand (defined for job.py by kitcfg)
  token:  dict(kind="token", t0=anchor, t1=anchor, keys=[(anchor, spec_index_of_card, u, v), ...])  u,v = 0..1 inside the card
  halo:   dict(kind="halo", img="caps name", t0=anchor, t1=anchor, center=(540, 640))  light-on-dark picture as an accent2 glow
Every insert sits BEHIND the person (the person matte is laid back on top) unless front=True."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import C
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
_imgs = {}
INSERTS = []

def load(name, blur=()):
    k = (name, tuple(map(tuple, blur)))
    if k not in _imgs:
        try: im = Image.open(f"caps/{name}.jpg").convert("RGB")
        except FileNotFoundError: raise SystemExit(f"caps/{name}.jpg is missing: run 'reel cards' (or copy the capture there)")
        for box in blur:                                   # never readable: pixelate, then blur
            box = tuple(int(v) for v in box); reg = im.crop(box)
            reg = reg.resize((max(1, reg.width // 10), max(1, reg.height // 10)), Image.BILINEAR).resize(reg.size, Image.NEAREST)
            im.paste(reg.filter(ImageFilter.GaussianBlur(6)), box[:2])
        _imgs[k] = im
    return _imgs[k]

def ease(x): x = min(1, max(0, x)); return 3 * x * x - 2 * x * x * x
def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def lerp(a, b, u): return a + (b - a) * u
def lerp_box(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))

def resolve(edl, spec):
    """anchors -> output seconds for the current cut"""
    P = edl["pieces"]; S = edl["segs"]
    def pic(n): return S[n]["b"]
    def at(anchor):
        pi, w, off = anchor; p = P[pi]
        if w == "^": return max(p["words"][0]["s"] + off, pic(p["segs"][0]))
        if w == "$": return (pic(P[pi + 1]["segs"][0]) if pi + 1 < len(P) else p["out1"] / edl["fps"]) + off
        if w.startswith("@"): return pic(p["segs"][int(w[1:])]) + off
        for x in p["words"]:
            if w.lower() in x["w"].lower():
                t = x["s"] + off
                return max(t, pic(x["seg"])) if x.get("first_in_seg") else t
        raise KeyError(f"word {w!r} not in line {pi}")
    INSERTS.clear()
    for sp in spec:
        ins = dict(sp); ins["t0"], ins["t1"] = at(sp["t0"]), at(sp["t1"])
        if sp.get("kind") == "token": ins["keys"] = [(at(k[0]), k[1], k[2], k[3]) for k in sp["keys"]]
        if "shots" in sp:
            shots = []
            for sh in sp["shots"]:
                d = dict(sh); d["t"] = max(ins["t0"], at(sh.get("t", sp["t0"])))
                if d.get("a") is None: d["a"] = (0, 0) + load(d["img"]).size      # default: the whole card
                d.setdefault("b", d["a"])
                if "cursor" in sh: d["cursor"] = [(d["t"] + dt, x, y, c) for dt, x, y, c in sh["cursor"]]
                shots.append(d)
            ins["shots"] = shots
        INSERTS.append(ins)
    return INSERTS

def bug_alpha(now, margin=0.45, ramp=0.25):
    """brand bug visibility: 0 near any insert, smooth 0.25 s ramps; pure function of time (chunk-safe)"""
    d = min([max(0.0, (i["t0"] - margin) - now, now - (i["t1"] + margin)) for i in INSERTS] or [9.0])
    return ease(d / ramp)
def front_active(now): return any(i.get("front") and i["t0"] - 0.1 <= now < i["t1"] + 0.1 for i in INSERTS)
def active(now): return [i for i in INSERTS if i["t0"] <= now < i["t1"]]

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return m
CURSOR = [(0, 0), (0, 30), (7, 23), (12, 34), (17, 32), (12, 21), (22, 21)]
def draw_cursor(img, x, y, press=0.0, scale=1.6):
    d = ImageDraw.Draw(img); s = scale * (1 - 0.12 * press); pts = [(x + px * s, y + py * s) for px, py in CURSOR]
    d.polygon([(px + 1.5, py + 2.5) for px, py in pts], fill=(0, 0, 0, 70))
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
def draw_ripple(img, x, y, u):
    if not (0 <= u <= 1): return
    d = ImageDraw.Draw(img); r = 10 + 46 * ease_out(u)
    d.ellipse([x - r, y - r, x + r, y + r], outline=C["accent"] + (int(200 * (1 - u)),), width=5)

def panel_image(content, r=24):
    """glass window around the content: rim, border, sheen, grab bar, soft shadow"""
    w, h = content.size; pad = 64; bar = 34; Wp, Hp = w + 2 * pad, h + 2 * pad + bar
    out = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); sh = Image.new("L", (Wp, Hp), 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad + 6, pad + 26, pad + w - 6, pad + h + 26], r, fill=120)
    out.paste(Image.new("RGBA", (Wp, Hp), (12, 10, 9, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)))
    rim = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle([pad - 9, pad - 9, pad + w + 8, pad + h + 8], r + 9, fill=C["light"] + (46,))
    out = Image.alpha_composite(out, rim)
    c = content.convert("RGBA"); c.putalpha(rounded_mask(w, h, r)); out.alpha_composite(c, (pad, pad))
    sheen = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sheen).polygon([(0, 0), (int(w * 0.55), 0), (int(w * 0.25), h), (0, h)], fill=16)
    sheen = Image.composite(sheen, Image.new("L", (w, h), 0), rounded_mask(w, h, r))
    out.paste(Image.new("RGBA", (w, h), (255, 255, 255, 255)), (pad, pad), sheen)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, outline=(255, 255, 255, 110), width=2)
    d.rounded_rectangle([Wp / 2 - 52, pad + h + 18, Wp / 2 + 52, pad + h + 29], 6, fill=C["light"] + (170,))
    return out, pad

def project_pt(cx, cy, x, y, ry, rx, f=1700.0):
    ry, rx = math.radians(ry), math.radians(rx)
    x1 = x * math.cos(ry); z1 = -x * math.sin(ry)
    y2 = y * math.cos(rx) - z1 * math.sin(rx); z2 = y * math.sin(rx) + z1 * math.cos(rx)
    k = f / (f + z2); return cx + x1 * k, cy + y2 * k
def project(cx, cy, w, h, ry, rx):
    return np.float32([project_pt(cx, cy, x, y, ry, rx) for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]])
def warp_rgba(img, dst):
    a = np.asarray(img, dtype=np.float32) / 255.0; pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (img.width, 0), (img.width, img.height), (0, img.height)]), dst)
    return cv2.warpPerspective(pm, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def fit(box, maxw, maxh):
    bw, bh = box[2] - box[0], box[3] - box[1]; s = min(maxw / bw, maxh / bh); return int(bw * s), int(bh * s)

def shot_content(shot, nxt, now, cw, ch):
    u = ease((now - shot["t"]) / max(0.01, ((nxt["t"] if nxt else shot["t"] + 3) - shot["t"])))
    box = lerp_box(shot["a"], shot["b"], u)
    src = load(shot["img"], shot.get("blur", ())).crop(tuple(int(round(v)) for v in box))
    img = src.resize((cw, ch), Image.LANCZOS if src.width > cw else Image.BICUBIC).convert("RGBA")
    keys = shot.get("cursor")
    if keys and now >= keys[0][0] - 0.05:
        kx, ky = cw / (box[2] - box[0]), ch / (box[3] - box[1])
        if now <= keys[0][0]: x, y = keys[0][1], keys[0][2]
        elif now >= keys[-1][0]: x, y = keys[-1][1], keys[-1][2]
        else:
            for (ta, xa, ya, _), (tb, xb, yb, _) in zip(keys, keys[1:]):
                if ta <= now <= tb: v = ease((now - ta) / (tb - ta)); x, y = lerp(xa, xb, v), lerp(ya, yb, v); break
        press = 0.0
        for (tk, xk, yk, click) in keys:
            if click:
                draw_ripple(img, (xk - box[0]) * kx, (yk - box[1]) * ky, (now - tk) / 0.45)
                if abs(now - tk) < 0.12: press = 1 - abs(now - tk) / 0.12
        draw_cursor(img, (x - box[0]) * kx, (y - box[1]) * ky, press)
    return img

def card_state(ins, now):
    """the transform panel_layer uses -> (cx, cy, Wp, Hp, ry, rx, pad, cw, ch, s)"""
    P = ins["place"]; cw, ch = fit(ins["shots"][0]["a"], P["maxw"], P["maxh"]); pad = 64; Wp, Hp = cw + 2 * pad, ch + 2 * pad + 34
    age, left = now - ins["t0"], ins["t1"] - now; ein = ease_out(age / 0.38); eout = ease(left / 0.24)
    s = lerp(0.86, 1.0, ein) * lerp(0.95, 1.0, eout); bob = 7 * math.sin(2 * math.pi * age / 3.4)
    ry = ins.get("ry", 0) * (1 + 0.9 * (1 - ein)) + 1.3 * math.sin(2 * math.pi * age / 4.3)
    rx = 3.0 + 0.8 * math.sin(2 * math.pi * age / 5.1)
    return P["cx"], P["top"] + ch / 2 + bob + 36 * (1 - ein), Wp, Hp, ry, rx, pad, cw, ch, s

def panel_layer(ins, now):
    shots = ins["shots"]; P = ins["place"]
    i = max(k for k, s in enumerate(shots) if s["t"] <= now) if now >= shots[0]["t"] else 0
    sh, nx = shots[i], (shots[i + 1] if i + 1 < len(shots) else None)
    cw, ch = fit(sh["a"], P["maxw"], P["maxh"]); content = shot_content(sh, nx, now, cw, ch)
    if i > 0 and now - sh["t"] < 0.26:                      # crossfade + size morph from the previous shot
        u = ease((now - sh["t"]) / 0.26); prev = shots[i - 1]; pw, ph = fit(prev["a"], P["maxw"], P["maxh"])
        mw, mh = int(lerp(pw, cw, u)), int(lerp(ph, ch, u))
        content = Image.blend(shot_content(prev, sh, now, pw, ph).resize((mw, mh), Image.BICUBIC), content.resize((mw, mh), Image.BICUBIC), u)
        cw, ch = mw, mh
    img, pad = panel_image(content)
    cx, _, _, _, ry, rx, _, _, _, s = card_state(ins, now)
    age, left = now - ins["t0"], ins["t1"] - now; ein = ease_out(age / 0.38); alpha = min(ein, ease(left / 0.24))
    cy = P["top"] + ch / 2 + 7 * math.sin(2 * math.pi * age / 3.4) + 36 * (1 - ein)
    return warp_rgba(img, project(cx, cy, img.width * s, img.height * s, ry, rx)) * alpha

def card_point(ins, now, u, v):
    cx, cy, Wp, Hp, ry, rx, pad, cw, ch, s = card_state(ins, now)
    return project_pt(cx, cy, (pad + u * cw - Wp / 2) * s, (pad + v * ch - Hp / 2) * s, ry, rx)

_TOKEN = None
def token_sprite():
    global _TOKEN
    if _TOKEN is None:
        S = 3; w, h = 76, 46; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=C["accent"] + (255,))
        for i in range(3):
            cx = (w / 2 + (i - 1) * 16) * S; cy = h / 2 * S; r = 5 * S; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C["light"] + (255,))
        sh = Image.new("RGBA", (w * S + 40, h * S + 40), (0, 0, 0, 0)); m = Image.new("L", sh.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([20, 26, 20 + w * S, 26 + h * S], radius=h * S // 2, fill=110)
        sh.paste(Image.new("RGBA", sh.size, (12, 10, 9, 255)), (0, 0), m.filter(ImageFilter.GaussianBlur(9))); sh.alpha_composite(im, (20, 20))
        _TOKEN = sh.resize((sh.width // S, sh.height // S), Image.LANCZOS)
    return _TOKEN

def token_layer(ins, now):
    keys = ins["keys"]
    if now <= keys[0][0]: ka = kb = keys[0]; u = 0.0
    elif now >= keys[-1][0]: ka = kb = keys[-1]; u = 0.0
    else:
        for ka, kb in zip(keys, keys[1:]):
            if ka[0] <= now <= kb[0]: u = ease((now - ka[0]) / max(1e-3, kb[0] - ka[0])); break
    pa = card_point(INSERTS[ka[1]], now, ka[2], ka[3]); pb = card_point(INSERTS[kb[1]], now, kb[2], kb[3])
    x, y = lerp(pa[0], pb[0], u), lerp(pa[1], pb[1], u) - 26 * math.sin(math.pi * u)
    age, left = now - ins["t0"], ins["t1"] - now
    sc = 0.5 + 0.5 * ease_out(age / 0.22); al = min(1.0, age / 0.12, max(0.0, left / 0.18))
    spr = token_sprite()
    if abs(sc - 1) > 1e-3: spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
    a = np.asarray(spr, dtype=np.float32) / 255.0; out = np.zeros((H, W, 4), np.float32)
    x0, y0 = int(round(x - a.shape[1] / 2)), int(round(y - a.shape[0] / 2))
    xs, ys, xe, ye = max(0, x0), max(0, y0), min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    if xe > xs and ye > ys:
        sub = a[ys - y0:ye - y0, xs - x0:xe - x0]
        out[ys:ye, xs:xe, :3] = sub[..., :3] * sub[..., 3:4] * al; out[ys:ye, xs:xe, 3] = sub[..., 3] * al
    return out

def composite(frame_rgb, layer, person_mask=None):
    """layer is premultiplied float; person_mask float (1 = person, stays in front)"""
    f = frame_rgb.astype(np.float32) / 255.0; over = layer[..., :3] + f * (1 - layer[..., 3:4])
    if person_mask is not None: m = person_mask[..., None]; over = f * m + over * (1 - m)
    return np.clip(over * 255 + 0.5, 0, 255).astype(np.uint8)

def halo_layer(ins, now):
    """kind="halo", img=caps name (light lines on dark, e.g. a graph view): a slowly turning accent2 constellation
    centred behind the head; optional center=(x, y) (default (540, 640)), size=(start, end) px"""
    g = load(ins["img"]).convert("L"); age, left = now - ins["t0"], ins["t1"] - now
    a = min(ease_out(age / 0.45), ease(left / 0.3)); s0, s1 = ins.get("size", (760, 880))
    size = int(lerp(s0, s1, ease_out(age / 1.8))); cx, cy = ins.get("center", (540, 640))
    g = g.rotate(-age * 6, resample=Image.BICUBIC).resize((size, size), Image.BICUBIC)
    lum = np.clip((np.asarray(g, dtype=np.float32) - 40) / 160.0, 0, 1) ** 0.8
    yy, xx = np.mgrid[0:size, 0:size]; rr = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    lum *= np.clip((1.02 - rr) / 0.12, 0, 1)
    col = np.array(C["accent2"], np.float32) / 255.0; out = np.zeros((H, W, 4), np.float32)
    x0, y0 = int(cx - size / 2), int(cy - size / 2); xs, ys, xe, ye = max(0, x0), max(0, y0), min(W, x0 + size), min(H, y0 + size)
    sub = lum[ys - y0:ye - y0, xs - x0:xe - x0] * 0.9 * a
    out[ys:ye, xs:xe, :3] = sub[..., None] * col; out[ys:ye, xs:xe, 3] = sub
    return out

def apply(frame_rgb, now, mask_fn):
    acts = active(now)
    if not acts: return frame_rgb, False
    m = mask_fn() if any(not i.get("front") for i in acts) else None
    for ins in acts:
        kind = ins.get("kind")
        layer = token_layer(ins, now) if kind == "token" else halo_layer(ins, now) if kind == "halo" else panel_layer(ins, now)
        frame_rgb = composite(frame_rgb, layer, None if ins.get("front") else m)
    return frame_rgb, True
