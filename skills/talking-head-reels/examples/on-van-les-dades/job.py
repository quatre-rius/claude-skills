# ---- job: temp_video_for_share 12 -> on-van-les-dades (test of the kit on video 12's decisions)
OUT_NAME = "on-van-les-dades"
# (nominal start, nominal end, subtitle text exactly as burned in, options) — the chosen take of each line
P = [
 (1.81, 6.21, "Si connectes la intel·ligència artificial al teu WhatsApp, saps per quines empreses hi passen les dades?", {}),
 (7.47, 9.35, "Soc l'Atza, de Quatre Rius, i t'ho explico en un minut.", {}),
 (16.14, 18.11, "Imagina't que un client t'escriu per demanar-te hora.", {}),
 (49.14, 55.36, "El missatge pot passar per WhatsApp, l'eina que gestiona l'automatització i el proveïdor del model d'intel·ligència artificial.", {}),
 (65.14, 68.32, "Però això vol dir que totes tres es guarden les dades? No necessàriament.", {}),
 (79.18, 82.40, "Depèn de cada servei, com estigui configurat i del contracte.", {}),
 (108.91, 113.22, "I aquí és on has de fer les preguntes següents a la persona que et munti el sistema d'intel·ligència artificial.", {}),
 (130.29, 134.82, "1. Les dades dels meus clients es faran servir per entrenar models d'intel·ligència artificial?", {}),
 (136.56, 139.91, "2. Com es processen les dades i quant de temps es guarden?", {}),
 (144.75, 149.12, "I 3. Si deixo de fer servir aquest servei, puc recuperar i eliminar les meves dades?", {}),
 (173.39, 179.27, "I una cosa més: no copiïs informació dels teus clients en eines d'intel·ligència artificial que no hagis verificat per a aquest ús.", {}),
 (197.33, 201.31, "I si treballes amb dades de salut, ves amb més compte, perquè aquestes tenen una protecció especial.", {}),
 (205.62, 209.03, "I tu, sabries respondre a aquestes tres preguntes de les eines que fas servir avui en dia?", {}),
 (216.91, 218.56, "Escriu-m'ho als comentaris, que us llegeixo.", {}),
]
# titles behind the head: (line, first word containing | None = line start, [(text, colour)...], kicker | None, seconds | None = to line end | "end")
TITLES = [
    (0, "saps", [("ON VAN LES DADES?", "coral")], None, None),
    (4, "No", [("NO", "ink"), ("NECESSÀRIAMENT", "coral")], None, None),
    (6, "preguntes", [("3 PREGUNTES", "coral")], None, None),
    (10, "copiïs", [("NO COPIÏS", "ink"), ("DADES DE CLIENTS", "coral")], None, None),
    (11, "salut,", [("DADES DE SALUT", "ink"), ("PROTECCIÓ ESPECIAL", "coral")], None, None),
    (13, "Escriu-m'ho", [("ESCRIU-M'HO", "cobalt"), ("ALS COMENTARIS", "coral")], None, "end"),
]
OVERRIDE = {(9, "3.", None): 0}                       # (line, word, next word | None): segment — from segwords' UNRESOLVED list
PIC_START = {(1, 0): 7.612, (3, 1): 51.10, (3, 2): 53.333, (4, 0): 65.233, (7, 0): 130.333, (8, 1): 137.733, (11, 0): 197.40}
MERGE = {(5, 0), (9, 0)}                              # keep this pause: blinks on both sides of it
SPECIAL = {"1.": 2, "2.": 2, "3.": 1, "l'automatització": 7, "ús.": 1}     # syllable counts the rule gets wrong
GLUE = {("al", "teu"), ("teu", "WhatsApp,"), ("les", "dades?"), ("dels", "meus"), ("meus", "clients"), ("de", "salut,"),
        ("una", "protecció"), ("protecció", "especial."), ("del", "contracte."), ("de", "cada"), ("cada", "servei,"),
        ("la", "persona"), ("el", "sistema"), ("les", "meves"), ("meves", "dades?"), ("un", "client"), ("avui", "en"),
        ("en", "dia?"), ("aquest", "ús."), ("aquest", "servei,"), ("quant", "de"), ("de", "temps")}
# floating windows (places measured on her silhouette with qc.py silhouette)
PA = dict(cx=205, top=300, maxw=320, maxh=267)        # left of her head
PB = dict(cx=540, top=232, maxw=320, maxh=267)        # above her head (bottom slips behind the hair)
PC = dict(cx=875, top=300, maxw=320, maxh=267)        # right of her head
PQ = dict(cx=540, top=275, maxw=820, maxh=206)        # wide checklist above her head
SPEC = [
    dict(place=PA, ry=16, t0=(2, "^", -0.02), t1=(4, "@1", 0.0), shots=[
        dict(t=(2, "^", -0.02), img="v12_1_whatsapp"), dict(t=(4, "guarden", -0.05), img="v12_1_whatsapp_q")]),
    dict(place=PB, ry=0, t0=(3, "@1", 0.0), t1=(4, "@1", 0.0), shots=[
        dict(t=(3, "@1", 0.0), img="v12_2_automatitzacio"), dict(t=(4, "guarden", 0.03), img="v12_2_automatitzacio_q")]),
    dict(place=PC, ry=-16, t0=(3, "@2", 0.0), t1=(4, "@1", 0.0), shots=[
        dict(t=(3, "@2", 0.0), img="v12_3_model"), dict(t=(4, "guarden", 0.11), img="v12_3_model_q")]),
    dict(kind="token", t0=(3, "^", 0.0), t1=(4, "guarden", -0.05), keys=[        # (anchor, SPEC index of the card, u, v)
        ((3, "^", 0.00), 0, 0.84, 0.62), ((3, "@1", 0.00), 0, 0.84, 0.62),
        ((3, "@1", 0.45), 1, 0.19, 0.68), ((3, "@1", 1.15), 1, 0.81, 0.68), ((3, "@2", 0.00), 1, 0.81, 0.68),
        ((3, "@2", 0.50), 2, 0.86, 0.40)]),
    dict(place=PQ, ry=0, t0=(7, "^", -0.02), t1=(9, "$", 0.0), shots=[
        dict(t=(7, "^", -0.02), img="v12_4_preguntes_1"), dict(t=(8, "^", -0.02), img="v12_4_preguntes_2"),
        dict(t=(9, "^", -0.02), img="v12_4_preguntes_3")]),
    one(PQ, 0, (12, "tres", -0.15), (12, "$", 0.0), "v12_4_preguntes_3"),
]
CARD_TITLE, CARD_KICKER, CARD_TOOLS = "On van les dades del teu WhatsApp amb IA", "LES TEVES DADES", ""
