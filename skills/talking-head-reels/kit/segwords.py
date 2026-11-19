"""Which subtitle word falls in which segment: transcribe each segment alone and align it to the line text.
-> work/segwords.json.  Read the printout: UNRESOLVED words and 'monotonic=False' lines need an OVERRIDE in job.py
(look at which segment's transcript holds the word; Whisper often repeats or invents words at a segment's end)."""
import sys, os, json, re, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcfg import *
import soundfile as sf
J = job(); P = J.P
a, sr = sf.read("src/audio.wav", dtype="float32"); rec = whisper("turbo", 2)
def norm(w): return re.sub(r"[^a-zàèéíïòóúüç·0-9]", "", w.lower().replace("'", "").replace("-", ""))
out = []
for L in json.load(open("work/cuts.json"))["lines"]:
    pi = L["piece"]; script = P[pi][2].split(); hyp = []; texts = []
    for si, (s0, s1) in enumerate(L["segs"]):
        t = transcribe(rec, a, sr, s0, s1); texts.append(t); hyp += [(norm(w), si) for w in t.split() if norm(w)]
    sm = difflib.SequenceMatcher(a=[norm(w) for w in script], b=[h[0] for h in hyp], autojunk=False)
    seg_of = [None] * len(script)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): seg_of[i1 + k] = hyp[j1 + k][1]
    for k in range(len(script)):                           # fill from neighbours only when both sides agree
        if seg_of[k] is None:
            lo = next((seg_of[q] for q in range(k - 1, -1, -1) if isinstance(seg_of[q], int)), 0)
            hi = next((seg_of[q] for q in range(k + 1, len(script)) if isinstance(seg_of[q], int)), len(L["segs"]) - 1)
            seg_of[k] = lo if lo == hi else ("?", lo, hi)
    mono = all(isinstance(x, int) for x in seg_of) and all(x <= y for x, y in zip(seg_of, seg_of[1:]))
    print(f"P{pi:02d} monotonic={mono}")
    for si, t in enumerate(texts):
        print(f"   seg{si} [{L['segs'][si][0]:.2f}-{L['segs'][si][1]:.2f}] whisper: {t}")
        print(f"          text:    {' '.join(w for w, g in zip(script, seg_of) if g == si)}")
    unk = [(w, g) for w, g in zip(script, seg_of) if not isinstance(g, int)]
    if unk: print("   UNRESOLVED:", unk)
    out.append(dict(piece=pi, seg_of=[g if isinstance(g, int) else None for g in seg_of], whisper=texts))
json.dump(out, open("work/segwords.json", "w"), ensure_ascii=False, indent=1)
