# ---- job: temp_video_for_share 11 -> quina-ia-en-catala   (figures checked on softcatala.org on the day of the edit)
OUT_NAME = "quina-ia-en-catala"
P = [
 (1.46, 4.99, "Quina IA funciona millor en català? ChatGPT, Claude o Gemini?", {}),
 (8.72, 10.98, "Doncs Softcatalà ja les ha posat a prova totes.", {}),
 (11.47, 14.02, "Soc l'Atza, de Quatre Rius, i t'explico els resultats en un minut.", {}),
 (46.93, 51.94, "Softcatalà ha creat un sistema per avaluar com funcionen diferents models d'intel·ligència artificial en català.", {}),
 (64.69, 67.94, "Els fan proves de comprensió, gramàtica, traducció i resums,", {}),
 (73.55, 76.61, "i fins i tot de si són capaços de mantenir el català en una conversa.", {}),
 (80.14, 81.15, "I saps qui queda primer?", {}),
 (95.02, 97.99, "Gemini 4 Argon, de Google, amb 71 punts.", {}),
 (103.22, 106.11, "Molt a prop, GPT-6 Astra, amb 70 punts.", {}),
 (119.25, 122.21, "I després, Claude Opus 5.5, amb 66.", {}),
 (128.94, 132.85, "Entre els dos primers, la diferència és tan petita que no podem dir que un sigui millor que l'altre.", {}),
 (149.04, 153.22, "I encara hi ha una cosa més curiosa: quan mires les proves per separat, el guanyador canvia.", {"start": 149.03}),
 (178.00, 181.54, "Claude destaca detectant si una frase és gramaticalment correcta,", {}),
 (188.10, 191.52, "GPT obté millor resultat resumint textos i seguint indicacions,", {"start": 188.105}),
 (196.05, 197.79, "i Gemini destaca mantenint el català,", {}),
 (204.98, 207.27, "fins i tot quan apareixen altres idiomes a la conversa.", {}),
 (230.00, 236.39, "Per tant, si treballes en català, no et fixis tant en quina IA té més bona puntuació, sinó en quina fa la tasca que tu necessites millor.", {}),
 (239.86, 242.15, "I tu, quina fas servir? Et parla bé en català?", {}),
 (242.77, 244.35, "Escriu-m'ho als comentaris, que us llegeixo.", {}),
]
TITLES = [
    (0, "ChatGPT,", [("QUINA IA EN CATALÀ?", "coral")], None, None),
    (6, None, [("QUI QUEDA", "ink"), ("PRIMER?", "coral")], None, None),
    (10, "petita", [("EMPAT", "ink"), ("TÈCNIC", "coral")], None, None),
    (11, "guanyador", [("EL GUANYADOR", "ink"), ("CANVIA", "coral")], None, None),
    (16, "fa", [("LA QUE FA", "ink"), ("LA TEVA TASCA", "coral")], None, None),
    (18, "Escriu-m'ho", [("ESCRIU-M'HO", "cobalt"), ("ALS COMENTARIS", "coral")], None, "end"),
]
OVERRIDE = {(0, "ChatGPT,", None): 1, (0, "Claude", None): 1, (16, "sinó", None): 1}
# later than the sound = J-cut past a blink; earlier = the picture leads in with eyes open
PIC_START = {(3, 0): 47.00, (8, 0): 103.10, (9, 0): 119.30, (11, 0): 149.167, (12, 0): 178.10, (13, 0): 187.975, (14, 0): 195.90}
MERGE = {(10, 0), (17, 0)}
SPECIAL = {"chatgpt,": 3, "gemini?": 3, "gemini": 3, "softcatalà": 4, "gpt-6": 4, "gpt": 3, "5.5,": 4, "71": 4, "70": 3, "66.": 4, "4": 2}
GLUE = {("Gemini", "4"), ("4", "Argon,"), ("GPT-6", "Astra,"), ("Claude", "Opus"), ("Opus", "5.5,"), ("71", "punts."), ("70", "punts."),
        ("amb", "71"), ("amb", "70"), ("amb", "66."), ("en", "català?"), ("el", "català,"), ("el", "català"), ("en", "català,"),
        ("la", "conversa."), ("una", "conversa."), ("els", "resultats"), ("a", "prova"), ("prova", "totes."), ("dos", "primers,"),
        ("més", "curiosa:"), ("per", "separat,"), ("el", "guanyador"), ("guanyador", "canvia."), ("una", "frase"), ("altres", "idiomes"),
        ("més", "bona"), ("bona", "puntuació,"), ("la", "tasca"), ("que", "l'altre."), ("fas", "servir?"), ("de", "Google,"),
        ("tan", "petita"), ("és", "tan")}
# places measured on her silhouette (qc.py silhouette): nothing essential where her head/shoulders cover it
CH_L = dict(cx=245, top=262, maxw=250, maxh=114)       # three name chips in a row above her head
CH_C = dict(cx=540, top=246, maxw=250, maxh=114)
CH_R = dict(cx=835, top=262, maxw=250, maxh=114)
PAGE = dict(cx=540, top=226, maxw=520, maxh=400)       # the real Softcatalà page, high on the wall
WIDE = dict(cx=540, top=250, maxw=820, maxh=236)       # the tests, above her head
TBL_R = dict(cx=890, top=280, maxw=310, maxh=540)      # the real results table, on the free wall to her left
SCORE = dict(cx=540, top=238, maxw=740, maxh=313)      # scoreboard above her head
WL = dict(cx=205, top=300, maxw=300, maxh=250)         # who wins each test: an arc around her head
WC = dict(cx=540, top=232, maxw=300, maxh=250)
WR = dict(cx=875, top=300, maxw=300, maxh=250)
SPEC = [
    one(CH_L, 12, (1, "^", -0.02), (1, "$", 0.0), "v11_chip_chatgpt"),
    one(CH_C, 0, (1, "^", 0.14), (1, "$", 0.0), "v11_chip_claude"),
    one(CH_R, -12, (1, "^", 0.28), (1, "$", 0.0), "v11_chip_gemini"),
    one(PAGE, -5, (3, "^", -0.02), (3, "$", 0.0), "v11_page"),
    dict(place=WIDE, ry=0, t0=(4, "^", -0.02), t1=(5, "$", 0.0), shots=[
        dict(t=(4, "^", -0.02), img="v11_proves_0"), dict(t=(4, "comprensió", -0.05), img="v11_proves_1"),
        dict(t=(4, "gramàtica", -0.05), img="v11_proves_2"), dict(t=(4, "traducció", -0.05), img="v11_proves_3"),
        dict(t=(4, "resums", -0.05), img="v11_proves_4"), dict(t=(5, "mantenir", -0.05), img="v11_proves_5")]),
    dict(place=TBL_R, ry=-18, t0=(7, "^", -0.02), t1=(9, "$", 0.0), shots=[
        dict(t=(7, "^", -0.02), img="v11_table_r1"), dict(t=(8, "^", -0.02), img="v11_table_r2"),
        dict(t=(9, "^", -0.02), img="v11_table_0"), dict(t=(9, "Claude", -0.05), img="v11_table_r4")]),
    dict(place=SCORE, ry=0, t0=(10, "^", -0.02), t1=(10, "petita", -0.10), shots=[
        dict(t=(10, "^", -0.02), img="v11_score"), dict(t=(10, "diferència", -0.05), img="v11_score_tie")]),
    one(WL, 16, (12, "^", -0.02), (15, "$", 0.0), "v11_win_claude"),
    one(WC, 0, (13, "^", -0.02), (15, "$", 0.0), "v11_win_gpt"),
    one(WR, -16, (14, "^", -0.02), (15, "$", 0.0), "v11_win_gemini"),
    dict(place=SCORE, ry=0, t0=(16, "fixis", -0.15), t1=(16, "@1", 0.0), shots=[
        dict(t=(16, "fixis", -0.15), img="v11_score"), dict(t=(16, "puntuació", -0.10), img="v11_score_strike")]),
]
CARD_TITLE, CARD_KICKER, CARD_TOOLS = "Quina IA funciona millor en català?", "IA EN CATALÀ", ""
