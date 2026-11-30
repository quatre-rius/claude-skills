#!/usr/bin/env bash
# One-time setup:  bash <skill folder>/kit/setup.sh        (about 1.3 GB of downloads, all from GitHub and PyPI)
# Installs into REELS_HOME (default ~/.talking-head-reels): a Python environment, the models, the fonts and the 'reel' launcher.
# Safe to run again: it only downloads what is missing.  WITH_SMALL=1 also gets Whisper small (a second opinion on doubtful words).
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"
RH="${REELS_HOME:-$HOME/.talking-head-reels}"
mkdir -p "$RH/models" "$RH/fonts" "$HOME/.u2net"
OS="$(uname -s)"

# ---- ffmpeg (with ffprobe)
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  echo "installing ffmpeg"
  if [ "$OS" = "Darwin" ]; then
    command -v brew >/dev/null || { echo "missing: ffmpeg. Install Homebrew (https://brew.sh), then run: brew install ffmpeg"; exit 1; }
    brew install ffmpeg
  elif command -v apt-get >/dev/null; then
    SUDO=""; [ "$(id -u)" = "0" ] || SUDO="sudo"
    $SUDO apt-get update -qq && $SUDO apt-get install -y -qq ffmpeg
  elif command -v dnf >/dev/null; then sudo dnf install -y ffmpeg
  elif command -v pacman >/dev/null; then sudo pacman -S --noconfirm ffmpeg
  else echo "missing: ffmpeg. Install it with your system's package manager, then run this again"; exit 1; fi
fi

# ---- Python environment (a venv, so nothing is installed system-wide; falls back to the system Python if venv is unavailable)
command -v python3 >/dev/null || { echo "missing: python3 (3.9 or newer)"; exit 1; }
if [ ! -x "$RH/venv/bin/python" ]; then python3 -m venv "$RH/venv" 2>/dev/null || rm -rf "$RH/venv"; fi
if [ -x "$RH/venv/bin/python" ]; then PY="$RH/venv/bin/python"; PIP="$PY -m pip install -q"
else PY="python3"; PIP="python3 -m pip install -q --break-system-packages"; fi
$PIP --upgrade pip >/dev/null 2>&1 || true
$PIP "sherpa-onnx==1.13.8" || $PIP sherpa-onnx
$PIP "rembg[cpu]==2.0.85" || $PIP "rembg[cpu]"
$PIP "onnxruntime<2" "opencv-python-headless<5" "soundfile<1" "scipy<2" "matplotlib<4" "pillow<13" "numpy<3"   # upper bounds: a new major version must not break setup

# ---- models
get() { [ -s "$2" ] || { echo "downloading $(basename "$2")"; curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
R=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
get $R/silero_vad.onnx "$RH/models/silero_vad.onnx"                                         # speech detection
get https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx \
    "$RH/models/face_detection_yunet_2023mar.onnx"                                          # face landmarks (gaze)
get https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx "$HOME/.u2net/u2net_human_seg.onnx"   # person matte
for m in turbo ${WITH_SMALL:+small}; do                                                     # Whisper (transcription)
  if [ ! -s "$RH/models/sherpa-onnx-whisper-$m/$m-tokens.txt" ]; then
    get $R/sherpa-onnx-whisper-$m.tar.bz2 "$RH/models/whisper-$m.tar.bz2"
    tar -xjf "$RH/models/whisper-$m.tar.bz2" -C "$RH/models" && rm -f "$RH/models/whisper-$m.tar.bz2"
    rm -f "$RH/models/sherpa-onnx-whisper-$m/$m-encoder.onnx" "$RH/models/sherpa-onnx-whisper-$m/$m-decoder.onnx"   # int8 is used
  fi
done

# ---- fonts named in brand.json (those with a "url"; a font without one must already be on disk)
"$PY" - "$KIT" "$RH" <<'PYEOF' | while IFS="$(printf '\t')" read -r url dest; do get "$url" "$dest"; done
import sys, os, json
kit, rh = sys.argv[1], sys.argv[2]
b = json.load(open(os.path.join(kit, "brand.default.json"), encoding="utf-8"))
p = os.path.join(rh, "brand.json")
if os.path.exists(p):
    for k, v in json.load(open(p, encoding="utf-8")).items():
        if isinstance(v, dict) and isinstance(b.get(k), dict): b[k].update(v)
        else: b[k] = v
for f in b["fonts"].values():
    if f.get("url"): print(f["url"] + "\t" + os.path.join(rh, "fonts", os.path.basename(f["file"])))
PYEOF

# ---- launcher:  ~/.talking-head-reels/reel <script> [args]
cat > "$RH/reel" <<LAUNCH
#!/usr/bin/env bash
exec bash "$KIT/reel" "\$@"
LAUNCH
chmod +x "$RH/reel"

# ---- check
cd "$KIT" && "$PY" - "$RH" <<'PYEOF'
import sys, os
rh = sys.argv[1]; miss = []
for mod in ("sherpa_onnx", "rembg", "cv2", "soundfile", "scipy", "matplotlib", "PIL", "numpy", "onnxruntime"):
    try: __import__(mod)
    except Exception as e: miss.append(f"python module {mod} ({e})")
for n in ("models/silero_vad.onnx", "models/face_detection_yunet_2023mar.onnx", "models/sherpa-onnx-whisper-turbo/turbo-encoder.int8.onnx"):
    if not os.path.exists(os.path.join(rh, n)): miss.append(n)
if not os.path.exists(os.path.expanduser("~/.u2net/u2net_human_seg.onnx")): miss.append("~/.u2net/u2net_human_seg.onnx")
os.environ["REELS_HOME"] = rh
import kitcfg
for p in (kitcfg.BRIC, kitcfg.MONO):
    if not os.path.exists(p): miss.append("font " + p)
print("kit ready" if not miss else "missing: " + ", ".join(miss))
PYEOF
