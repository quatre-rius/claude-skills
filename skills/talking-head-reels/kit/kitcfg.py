"""Shared paths, brand settings and helpers for the reel kit.  Every script runs from the job folder
(src/raw.mp4, job.py, cards.py, caps/, work/, out/).  Run the scripts through the launcher: ~/.talking-head-reels/reel <script> ...

Settings come from brand.json, merged in this order (later wins): kit/brand.default.json, ~/.talking-head-reels/brand.json,
./brand.json in the job folder.  Models, fonts and the Python environment live in REELS_HOME (default ~/.talking-head-reels)."""
import os, json
KIT = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get("REELS_HOME", os.path.expanduser("~/.talking-head-reels"))
MODELS, FONTS = f"{HOME}/models", f"{HOME}/fonts"
W, H, FPS = 1080, 1920, 30

def load_brand():
    b = json.load(open(f"{KIT}/brand.default.json", encoding="utf-8")); b["_dirs"] = [KIT]
    for p in (f"{HOME}/brand.json", "brand.json"):
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8")).items():
                if isinstance(v, dict) and isinstance(b.get(k), dict): b[k].update(v)
                else: b[k] = v
            b["_dirs"].insert(0, os.path.dirname(os.path.abspath(p)))
    return b
BRAND = load_brand()
def _rgb(v):
    if isinstance(v, str): v = v.lstrip("#"); return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(v)
C = {k: _rgb(v) for k, v in BRAND["colors"].items()}
# the kit's code and older jobs call the three accents by these names
C.setdefault("coral", C["accent"]); C.setdefault("cobalt", C["accent2"]); C.setdefault("purple", C["accent3"])
def _find(name):
    """a font or logo file: absolute path, next to a brand.json, or in REELS_HOME/fonts"""
    if not name: return None
    for p in [name] + [os.path.join(d, name) for d in BRAND["_dirs"]] + [os.path.join(FONTS, os.path.basename(name))]:
        if os.path.exists(os.path.expanduser(p)): return os.path.expanduser(p)
    return os.path.join(FONTS, os.path.basename(name))
BRIC, MONO = _find(BRAND["fonts"]["display"]["file"]), _find(BRAND["fonts"]["mono"]["file"])   # display font, label font
NAME, HANDLE, LANG = BRAND.get("name", ""), BRAND.get("handle", ""), BRAND.get("language", "ca")

def font(path, size, wght=800, opsz=None):
    """a font at a size; for a variable font the weight axis is set to wght and the optical-size axis to the size.
    A static font ignores wght: point brand.json at its bold file."""
    from PIL import ImageFont
    f = ImageFont.truetype(path, int(size))
    try: axes = f.get_variation_axes()
    except Exception: return f
    vals = []
    for a in axes:
        n = a.get("name", b""); n = (n.decode("utf-8", "ignore") if isinstance(n, bytes) else str(n)).lower()
        v = wght if "weight" in n else (size * 0.75 if opsz is None else opsz) if "optical" in n else a["default"]
        vals.append(min(a["maximum"], max(a["minimum"], v)))
    f.set_variation_by_axes(vals); return f

_logo = None
def logo_image():
    """the brand mark as RGBA (brand.json "logo": a square PNG with transparency); without one, a plain accent dot"""
    global _logo
    if _logo is None:
        from PIL import Image, ImageDraw
        p = _find(BRAND.get("logo"))
        if p and os.path.exists(p): _logo = Image.open(p).convert("RGBA")
        else:
            _logo = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(_logo).ellipse([56, 56, 456, 456], fill=C["accent"] + (255,))
    return _logo

def job():
    """the per-video settings: job.py in the current folder"""
    def one(place, ry, t0, t1, img, **kw): return dict(place=place, ry=ry, t0=t0, t1=t1, shots=[dict(t=t0, img=img)], **kw)
    g = {"one": one}; exec(open("job.py", encoding="utf-8").read(), g)
    d = dict(P=[], TITLES=[], OVERRIDE={}, PIC_START={}, MERGE=set(), SPECIAL={}, GLUE=set(), SPEC=[],
             OUT_NAME="reel", CARD_TITLE="", CARD_KICKER="", CARD_TOOLS="", WIPE_FRAMES=14, ZOOMS=(1.0, 1.10), INSET=0, HIDE=[])
    for k in d: d[k] = g.get(k, d[k])
    return type("Job", (), d)

def whisper(name="turbo", threads=2):
    import sherpa_onnx
    m = f"{MODELS}/sherpa-onnx-whisper-{name}/{name}"
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m + "-encoder.int8.onnx", decoder=m + "-decoder.int8.onnx",
                                                      tokens=m + "-tokens.txt", language=LANG, task="transcribe", num_threads=threads)

def transcribe(rec, a, sr, s, e):
    """Whisper drops or clips the last word of a tight window: always pad 0.3 s before and 2 s of silence after"""
    import numpy as np
    x = np.concatenate([np.zeros(int(sr * 0.3), np.float32), a[int(max(0, s) * sr):int(e * sr)], np.zeros(sr * 2, np.float32)])
    st = rec.create_stream(); st.accept_waveform(sr, x); rec.decode_stream(st); return st.result.text.strip()

def energy_db(a, sr, hop_s=0.005, win_s=0.02):
    import numpy as np
    hop, win = int(sr * hop_s), int(sr * win_s)
    en = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + win] ** 2)) + 1e-9) for i in range(0, len(a) - win, hop)])
    return en, (np.arange(len(en)) * hop + win / 2) / sr

def noise_floor(a, sr):
    import numpy as np
    hop = sr // 100
    return float(np.percentile([20 * np.log10(np.sqrt(np.mean(a[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(a) - hop, hop)], 10))

def src_vf(path="src/raw.mp4"):
    """'' when the recording is 1080x1920 once rotated (the phone's normal output), else a scale + centre crop to fill it.
    job.INSET = N (px) shifts the picture down by N at full width for recordings framed with the head at the top (the DJI
    ones): the bottom N px are cropped away and the top band is the frame's own top rows stretched and softened, so the
    wall continues; titles then fit above the head. Applied wherever the kit decodes src/raw.mp4 (render, qc)."""
    import subprocess, json as _json
    try:
        s = _json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=width,height:stream_side_data=rotation:stream_tags=rotate", "-of", "json", path],
                                       capture_output=True, text=True).stdout)["streams"][0]
    except Exception: return ""
    w, h = s["width"], s["height"]
    rot = [float(d["rotation"]) for d in s.get("side_data_list", []) if "rotation" in d] + [float(s.get("tags", {}).get("rotate", 0))]
    if any(abs(r) % 180 == 90 for r in rot): w, h = h, w
    vf = "" if (w, h) == (W, H) else f",scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    n = int(job().INSET) if os.path.exists("job.py") else 0
    if n > 0:
        vf += (f",split[_m][_t];[_t]crop={W}:24:0:0,scale={W}:{n},gblur=sigma=14[_b];[_m]crop={W}:{H - n}:0:0[_p];[_b][_p]vstack")
    return vf
