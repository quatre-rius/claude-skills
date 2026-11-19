"""Brand card helpers for the floating windows -> caps/<name>.jpg.   In the job's cards.py:
    from cardlib import *            (run it with:  ~/.talking-head-reels/reel cards)
Cards are drawn at S=3x the size they appear in frame: give every coordinate and font size in FRAME px (xy() scales).
Colours are the brand.json names: accent / accent2 / accent3 / ink / paper / light / panel / mute. bric() is the display
font, mono() the label font. Keep cards left-aligned. Any figure carries its source line."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import C, BRIC, MONO, font, logo_image
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 3
_f = {}
def bric(px, w=800):
    k = (px, w)
    if k not in _f:
        _f[k] = font(BRIC, int(px * S), w, opsz=px * 0.75)
    return _f[k]
def mono(px):
    k = ("m", px)
    if k not in _f: _f[k] = font(MONO, int(px * S), 700)
    return _f[k]
def canvas(w, h, bg="light"):
    im = Image.new("RGB", (int(w * S), int(h * S)), C[bg]); return im, ImageDraw.Draw(im)
def xy(*v): return [int(round(a * S)) for a in v]
def save(im, name):
    os.makedirs("caps", exist_ok=True); im.save(f"caps/{name}.jpg", quality=95); print(f"caps/{name}.jpg", im.size, "->", (im.width // S, im.height // S))
def text(d, x, y, s, px=32, w=800, col="ink", anchor="ls"): d.text(xy(x, y), s, font=bric(px, w), fill=C[col], anchor=anchor)
def tracked(d, x, y, s, font, fill, track=2.0, anchor="ls"):
    """letter-spaced label (fill: a C key or an RGB tuple); returns the x after the last letter"""
    fill = C[fill] if isinstance(fill, str) else fill
    for ch in s: d.text(xy(x, y), ch, font=font, fill=fill, anchor=anchor); x += font.getlength(ch) / S + track
    return x
def kicker(d, x, y, s, col="accent", px=17): return tracked(d, x, y, s.upper(), mono(px), col, 2.0)
def source(d, x, y, s, px=13): return tracked(d, x, y, s.upper(), mono(px), "mute", 1.4)       # "SOURCE: NAME · MONTH YEAR"
def badge(d, x, y, n, col="accent", r=18):
    d.ellipse(xy(x, y, x + 2 * r, y + 2 * r), fill=C[col]); d.text(xy(x + r, y + r + 1), str(n), font=bric(r * 1.25, 800), fill=C["light"], anchor="mm")
def qmark(d, w, r=27):
    x = w - 22 - 2 * r; y = 18; d.ellipse(xy(x, y, x + 2 * r, y + 2 * r), fill=C["accent"])
    d.text(xy(x + r, y + r + 2), "?", font=bric(38, 800), fill=C["light"], anchor="mm")
def pill(d, x, y, s, size=28, fill="panel", fg="ink"):
    f = bric(size, 700); w = f.getlength(s) / S + 36; h = size + 26
    d.rounded_rectangle(xy(x, y, x + w, y + h), radius=h / 2 * S, fill=C[fill]); d.text(xy(x + 18, y + h / 2 + 1), s, font=f, fill=C[fg], anchor="lm")
    return x + w
def bubble(d, x0, y0, x1, y1, lines, fill="panel", size=24, tail=True, meta=None):
    d.rounded_rectangle(xy(x0, y0, x1, y1), radius=18 * S, fill=C[fill])
    if tail: d.polygon([tuple(xy(x0 + 6, y1 - 20)), tuple(xy(x0 - 10, y1 + 4)), tuple(xy(x0 + 26, y1 - 4))], fill=C[fill])
    for i, t in enumerate(lines): d.text(xy(x0 + 16, y0 + 14 + i * (size + 6)), t, font=bric(size, 600), fill=C["ink"], anchor="la")
    if meta: d.text(xy(x1 - 14, y1 - 12), meta, font=mono(13), fill=C["mute"], anchor="rd")
def logo(im, x, y, px, col=None):
    """the brand mark at px size; col recolours it"""
    a = logo_image().resize((int(px * S), int(px * S)), Image.LANCZOS)
    if col: solid = Image.new("RGBA", a.size, C[col] + (255,)); solid.putalpha(a.getchannel("A")); a = solid
    im.paste(a, tuple(xy(x, y)), a)
def wrap(s, font, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if font.getlength(t) / S <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
def blur_box(im, box):
    """make a region unreadable for good (names, private data): pixelate, then blur. box in the image's own px"""
    box = tuple(int(v) for v in box); reg = im.crop(box)
    reg = reg.resize((max(1, reg.width // 10), max(1, reg.height // 10)), Image.BILINEAR).resize(reg.size, Image.NEAREST)
    im.paste(reg.filter(ImageFilter.GaussianBlur(6)), box[:2]); return im
def real(src, box, name, pad=0, bg=(255, 255, 255), blur=()):
    """crop a real screenshot from caps/raw/ (box in its px) into a window card; blur boxes are relative to the crop"""
    im = Image.open(f"caps/raw/{src}").convert("RGB").crop(box)
    for b in blur: blur_box(im, b)
    if pad: p = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), bg); p.paste(im, (pad, pad)); im = p
    im.save(f"caps/{name}.jpg", quality=95); print(f"caps/{name}.jpg", im.size); return im
asterisk = logo
