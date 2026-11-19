# Un job.py per vídeo. Els temps són segons de src/raw.mp4. Les línies i els segments es compten des de 0.
OUT_NAME = "tema-del-video"                     # minúscules amb guionets; serà out/<nom>.mp4 i out/<nom>.srt
P = [  # (inici, final, text exacte amb tota la puntuació, opcions): la presa triada de cada línia, en l'ordre del guió
 # (1.46, 4.99, "Quina IA funciona millor en català? ChatGPT, Claude o Gemini?", {}),
 # (8.72, 10.98, "Doncs algú ja les ha posat a prova totes.", {"start": 8.70}),
]
TITLES = [  # (línia, primera paraula que el conté | None = inici de línia, [(TEXT, color), ...], etiqueta | None, segons | None = fins al final de la línia | "end")
    # (0, "ChatGPT,", [("QUINA IA EN CATALÀ?", "accent")], None, None),                            el ganxo: una línia, gran
    # (4, "petita", [("EMPAT", "ink"), ("TÈCNIC", "accent")], None, None),                          un títol de dues línies
    # (9, "Escriu-m'ho", [("ESCRIU-M'HO", "accent2"), ("ALS COMENTARIS", "accent")], None, "end"),  la crida a l'acció, si n'hi ha
]
OVERRIDE = {}      # (línia, "paraula" tal com és a P, paraula següent | None): segment, amb la numeració que imprimeix 'reel build'
PIC_START = {}     # (línia, segment): segon d'origen on comença la imatge del segment (arreglar un parpelleig, 5 fotogrames com a màxim)
MERGE = set()      # {(línia, segment)}: conserva la pausa de després d'aquest segment, amb la numeració que imprimeix 'reel segwords'
SPECIAL = {}       # {"paraula": síl·labes}, en minúscules i amb puntuació, on la regla de comptar falla (números, sigles, noms)
GLUE = set()       # {("paraula", "següent")} tal com són a P: no tallis mai un subtítol entre aquestes dues paraules
INSET = 0          # píxels que baixa la imatge quan el cap toca la part de dalt del quadre (prova 300); la paret es continua per sobre
HIDE = []          # [(x0, y0, x1, y1)] caixes, en píxels d'origen, d'un objecte fix de la paret que s'ha d'esborrar darrere els títols
ZOOMS = (1.0, 1.10)   # nivells de zoom, alternats a cada tall
ABOVE = dict(cx=540, top=250, maxw=820, maxh=236)
SIDE_R = dict(cx=875, top=300, maxw=320, maxh=267)
SPEC = [           # panells flotants; les imatges surten de cards.py (caps/<nom>.jpg). Sintaxi: el comentari inicial de kit/panels.py
    # one(ABOVE, 0, (1, "^", -0.02), (1, "prova", -0.10), "nom_targeta"),
    # dict(place=SIDE_R, ry=-16, t0=(1, "prova", -0.05), t1=(1, "$", 0.0), shots=[
    #     dict(t=(1, "prova", -0.05), img="llista_1"), dict(t=(1, "totes", -0.05), img="llista_2")]),
]
CARD_TITLE, CARD_KICKER, CARD_TOOLS = "La frase de la targeta final.", "TEMA", ""
