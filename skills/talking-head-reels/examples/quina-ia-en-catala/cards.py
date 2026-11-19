"""Cards for this video -> caps/*.jpg: brand cards + crops of the real Softcatalà page (caps/raw/, captured on the Mac:
page top at 1x CSS px, results table at 2x).  Every number on a card was checked on the live page the day of the edit."""
from cardlib import *

for name, maker in (("ChatGPT", "OpenAI"), ("Claude", "Anthropic"), ("Gemini", "Google")):          # 1. the three names in the hook
    im, d = canvas(260, 118); text(d, 24, 66, name, 44); tracked(d, 25, 98, maker.upper(), mono(15), "mute", 1.5)
    save(im, f"v11_chip_{name.lower()}")

PILLS = ["Comprensió", "Gramàtica", "Traducció", "Resums"]                                            # 2. the tests, one per shot
for n in range(6):
    im, d = canvas(820, 236); kicker(d, 26, 44, "Les proves de Softcatalà"); x = 26
    for t in PILLS[:n]: x = pill(d, x, 66, t) + 12
    if n >= 5: pill(d, 26, 142, "Mantenir el català en una conversa", fill="coral", fg="light")
    save(im, f"v11_proves_{n}")

T = Image.open("caps/raw/table_full.jpg").convert("RGB"); Y0, Y1 = 78, 788                            # 3. the real table: Model | … | CLAM
model = T.crop((46, Y0, 279, Y1)); clam = T.crop((1841, Y0, 1972, Y1)); gw = 54
gap = T.crop((300, Y0, 300 + gw, Y1)); gap.paste(T.crop((300, Y0, 300 + gw, 220)).resize((gw, 220 - Y0)), (0, 0))
gd = ImageDraw.Draw(gap); gd.rectangle([0, 0, gw - 1, 220 - Y0 - 3], fill=T.getpixel((285, 100)))
fb = font(BRIC, 34, 700); gd.text((gw / 2, (220 - Y0) / 2), "…", font=fb, fill=(60, 60, 60), anchor="mm")
WT, HT = model.width + gw + clam.width, Y1 - Y0; tab = Image.new("RGB", (WT, HT), (255, 255, 255))
tab.paste(model, (0, 0)); tab.paste(gap, (model.width, 0)); tab.paste(clam, (model.width + gw, 0))
ROWS = [(224, 362), (365, 504), (507, 646), (649, 787)]
def hl(img, r):
    im = img.copy(); a, b = ROWS[r]
    ImageDraw.Draw(im, "RGBA").rounded_rectangle([3, a - Y0 + 2, WT - 4, b - Y0 - 2], radius=14, outline=C["coral"] + (255,), width=8); return im
for tag, r in (("0", None), ("r1", 0), ("r2", 1), ("r4", 3)):
    im = Image.new("RGB", (WT + 24, HT + 24), (255, 255, 255)); im.paste(tab if r is None else hl(tab, r), (12, 12)); save(im, f"v11_table_{tag}")

real("pagetop_full.jpg", (0, 0, 1024, 785), "v11_page")                                              # 4. the real page header

SB = [("Gemini 4 Argon", "GOOGLE", "71"), ("GPT-6 Astra", "OPENAI", "70"), ("Claude Opus 5.5", "ANTHROPIC", "66")]   # 5. scoreboard
def scoreboard(tie=False, strike=False):
    im, d = canvas(780, 330); tracked(d, 28, 44, "ÍNDEX CLAM · EL MILLOR DE CADA MARCA", mono(16), "coral", 1.6)
    for i, (name, maker, sc) in enumerate(SB):
        y = 104 + i * 70; text(d, 28, y, name, 36); tracked(d, 30, y + 24, maker, mono(13), "mute", 1.4)
        text(d, 520, y + 6, sc, 54, col="coral" if i == 0 else "ink", anchor="rs")
        if strike: d.line(xy(520 - 74, y - 12, 520 + 6, y - 12), fill=C["coral"], width=6 * S)
    if tie:
        x = 548; y0, y1 = 70, 186
        for seg in ((x, y0, x + 18, y0), (x + 18, y0, x + 18, y1), (x, y1, x + 18, y1), (x + 18, (y0 + y1) / 2, x + 34, (y0 + y1) / 2)):
            d.line(xy(*seg), fill=C["coral"], width=4 * S)
        text(d, x + 44, (y0 + y1) / 2 - 16, "< 2 punts:", 26, col="coral"); text(d, x + 44, (y0 + y1) / 2 + 16, "no concloent", 26, col="coral")
    source(d, 28, 330 - 22, "Font: Softcatalà · octubre 2026"); return im
save(scoreboard(), "v11_score"); save(scoreboard(tie=True), "v11_score_tie"); save(scoreboard(strike=True), "v11_score_strike")

for name, test, big, full, col in (("v11_win_claude", ["GRAMÀTICA"], "Claude", "Claude Opus 5.5", "purple"),       # 6. who wins each test
                                   ("v11_win_gpt", ["RESUMS I", "INSTRUCCIONS"], "GPT", "GPT-6 Astra", "cobalt"),
                                   ("v11_win_gemini", ["MANTENIR", "EL CATALÀ"], "Gemini", "Gemini 4 Argon", "coral")):
    im, d = canvas(300, 250); d.rounded_rectangle(xy(22, 22, 82, 52), radius=15 * S, fill=C[col]); text(d, 52, 38, "1r", 20, col="light", anchor="mm")
    for j, t in enumerate(test): tracked(d, 24, 84 + j * 22, t, mono(17), col, 1.6)
    text(d, 22, 84 + len(test) * 22 + 58, big, 58); tracked(d, 24, 232, full.upper(), mono(13), "mute", 1.2); save(im, name)
