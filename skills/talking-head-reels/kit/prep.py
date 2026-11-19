"""Analysis of the raw recording.   reel prep all | audio | transcribe | vad | gaze | takes s-e [s-e ...]
audio:      src/raw.mp4 -> src/audio.wav (16 kHz mono)
transcribe: speech chunks (Silero, 0.35 s silences) transcribed with Whisper turbo -> work/coarse.json (every take, retakes too)
takes:      re-transcribe chosen windows with turbo (and small, if installed) to compare takes and settle doubtful words
vad:        Silero speech probability every 8 ms -> work/vadprob.npy
gaze:       head turn per frame (YuNet landmarks, roll removed) -> work/gaze.npy  [frame, yaw, pitch, score]
            yaw + = nose toward screen-right. Facing camera ~ +0.02..+0.06; |yaw - median| > ~0.12 is a visible turn."""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import numpy as np
os.makedirs("work", exist_ok=True)

def audio():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "src/raw.mp4", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", "src/audio.wav"], check=True)

def load():
    import soundfile as sf
    return sf.read("src/audio.wav", dtype="float32")

def vad_chunks(a, sr, min_sil=0.35, thr=0.45):
    import sherpa_onnx
    cfg = sherpa_onnx.VadModelConfig(); cfg.silero_vad.model = f"{MODELS}/silero_vad.onnx"; cfg.silero_vad.threshold = thr
    cfg.silero_vad.min_silence_duration = min_sil; cfg.silero_vad.min_speech_duration = 0.08; cfg.silero_vad.max_speech_duration = 25
    cfg.sample_rate = sr
    v = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=900); ws = cfg.silero_vad.window_size; out = []
    def drain():
        while not v.empty():
            s = v.front; out.append((s.start / sr, (s.start + len(s.samples)) / sr)); v.pop()
    for i in range(0, len(a) - ws, ws): v.accept_waveform(a[i:i + ws]); drain()
    v.flush(); drain(); return out

def transcribe_all():
    a, sr = load(); rec = whisper("turbo"); rows = []; t0 = time.time()
    for s, e in vad_chunks(a, sr):
        txt = transcribe(rec, a, sr, s - 0.05, e + 0.08); rows.append(dict(s=round(s, 2), e=round(e, 2), text=txt))
        print(f"[{s:7.2f}-{e:7.2f}] {txt}", flush=True)
    json.dump(rows, open("work/coarse.json", "w"), ensure_ascii=False, indent=1); print("took", round(time.time() - t0), "s")

def takes(wins):
    a, sr = load(); recs = {"turbo": whisper("turbo")}
    if os.path.exists(f"{MODELS}/sherpa-onnx-whisper-small"): recs["small"] = whisper("small")   # reel setup with WITH_SMALL=1
    for w in wins:
        s, e = (float(x) for x in w.split("-"))
        print(f"[{s:7.2f}-{e:7.2f}] T: {transcribe(recs['turbo'], a, sr, s, e)}", flush=True)
        if "small" in recs: print(f"{'':17s} S: {transcribe(recs['small'], a, sr, s, e)}", flush=True)

def vad():
    import onnxruntime as ort
    a, sr = load(); s = ort.InferenceSession(f"{MODELS}/silero_vad.onnx"); N = 512; T, V = [], []
    for off in (0, 128, 256, 384):                       # four interleaved passes of the 32 ms model -> 8 ms resolution
        h = np.zeros((2, 1, 64), np.float32); c = np.zeros((2, 1, 64), np.float32); pr = []
        for i in range(off, len(a) - N, N):
            p, h, c = s.run(None, {"x": a[i:i + N][None], "h": h, "c": c}); pr.append(float(p[0, 0]))
        T.append((off + np.arange(len(pr)) * N + N / 2) / sr); V.append(np.array(pr, np.float32))
    T, V = np.concatenate(T), np.concatenate(V); o = np.argsort(T)
    np.save("work/vadprob.npy", np.stack([T[o], V[o]], 1)); print("vad frames", len(T))

def gaze():
    import cv2
    W2, H2 = 540, 960
    det = cv2.FaceDetectorYN.create(f"{MODELS}/face_detection_yunet_2023mar.onnx", "", (W2, H2), 0.6, 0.3, 5000)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "src/raw.mp4", "-vf", f"fps={FPS},scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2}", "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    rows = []; n = 0; sz = W2 * H2 * 3
    while True:
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        _, faces = det.detect(np.frombuffer(b, np.uint8).reshape(H2, W2, 3))
        if faces is None or len(faces) == 0: rows.append((n, np.nan, np.nan, 0.0))
        else:
            f = max(faces, key=lambda r: r[2] * r[3]); re_, le, nose, rm, lm = f[4:6], f[6:8], f[8:10], f[10:12], f[12:14]
            mid = (re_ + le) / 2; v = le - re_; ed = np.linalg.norm(v) + 1e-6; ang = np.arctan2(v[1], v[0])
            c, s_ = np.cos(-ang), np.sin(-ang)               # level the eye line: head roll is not a turn
            rot = lambda p: np.array([c * (p[0] - mid[0]) - s_ * (p[1] - mid[1]), s_ * (p[0] - mid[0]) + c * (p[1] - mid[1])])
            n2 = rot(nose); m2 = rot((rm + lm) / 2)
            rows.append((n, n2[0] / ed, n2[1] / (abs(m2[1]) + 1e-6), float(f[14])))
        n += 1
    np.save("work/gaze.npy", np.array(rows, dtype=np.float32)); print("gaze frames", n)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("audio", "all"): audio()
    if cmd in ("vad", "all"): vad()
    if cmd in ("gaze", "all"): gaze()
    if cmd in ("transcribe", "all"): transcribe_all()
    if cmd == "takes": takes(sys.argv[2:])
