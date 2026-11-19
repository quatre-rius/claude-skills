"""Brand cards for this video -> caps/*.jpg   (python3 cards.py)"""
from cardlib import *

W1, H1 = 300, 250
for q in (False, True):                                      # 1 — WhatsApp: the client's message
    im, d = canvas(W1, H1); badge(d, 22, 22, 1); text(d, 22, 98, "WhatsApp", 32)
    bubble(d, 34, 124, 270, 214, ["Tens hora per", "dijous?"], meta="10:42")
    if q: qmark(d, W1)
    save(im, "v12_1_whatsapp" + ("_q" if q else ""))
for q in (False, True):                                      # 2 — the automation tool: a three-step flow
    im, d = canvas(W1, H1); badge(d, 22, 22, 2); text(d, 22, 98, "Automatització", 30)
    cy = 170; xs = (58, 150, 242)
    for xa, xb in zip(xs, xs[1:]):
        d.line(xy(xa + 30, cy, xb - 30, cy), fill=C["cobalt"], width=4 * S)
        d.polygon([tuple(xy(xb - 30, cy)), tuple(xy(xb - 42, cy - 7)), tuple(xy(xb - 42, cy + 7))], fill=C["cobalt"])
    for i, x in enumerate(xs):
        d.rounded_rectangle(xy(x - 28, cy - 28, x + 28, cy + 28), radius=12 * S, outline=C["cobalt"], width=4 * S, fill=C["light"] if i < 2 else C["cobalt"])
    d.rounded_rectangle(xy(xs[0] - 13, cy - 9, xs[0] + 13, cy + 7), radius=6 * S, fill=C["coral"])
    for k in range(3): d.line(xy(xs[1] - 12, cy - 9 + k * 9, xs[1] + 12, cy - 9 + k * 9), fill=C["cobalt"], width=3 * S)
    d.rounded_rectangle(xy(xs[2] - 13, cy - 9, xs[2] + 13, cy + 7), radius=6 * S, fill=C["light"])
    d.text(xy(22, 228), "rep · mira · respon", font=mono(14), fill=C["mute"], anchor="ls")
    if q: qmark(d, W1)
    save(im, "v12_2_automatitzacio" + ("_q" if q else ""))
for q in (False, True):                                      # 3 — the AI model provider (purple = AI)
    im, d = canvas(W1, H1); badge(d, 22, 22, 3, col="purple"); text(d, 22, 98, "Model d'IA", 32)
    d.rounded_rectangle(xy(22, 116, 278, 226), radius=16 * S, outline=C["purple"], width=3 * S, fill=C["light"])
    bubble(d, 38, 130, 262, 182, ["Tens hora per dijous?"], fill="paper", size=18, tail=False)
    for k, wv in enumerate((0.78, 0.52)):
        d.rounded_rectangle(xy(38, 194 + k * 14, 38 + 224 * wv, 202 + k * 14), radius=4 * S, fill=C["purple"] if k == 0 else (199, 173, 214))
    if q: qmark(d, W1)
    save(im, "v12_3_model" + ("_q" if q else ""))
QS = [("1", "Es faran servir per entrenar models d'IA?"), ("2", "Com es processen i quant de temps es guarden?"), ("3", "Les puc recuperar i eliminar?")]
for n in (1, 2, 3):                                          # 4 — the three questions, built up one per shot (same canvas: crossfade in place)
    im, d = canvas(820, 206); d.text(xy(26, 42), "LES DADES DELS TEUS CLIENTS", font=mono(17), fill=C["coral"], anchor="ls")
    for i, (num, t) in enumerate(QS[:n]): y = 62 + i * 46; badge(d, 26, y, num, r=17); text(d, 74, y + 28, t, 30, 700)
    save(im, f"v12_4_preguntes_{n}")
