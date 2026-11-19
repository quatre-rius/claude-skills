"""Targetes d'aquest vídeo -> caps/*.jpg.   S'executa amb:  ~/.talking-head-reels/reel cards
Mides i posicions en píxels de quadre (el kit desa a 3x). Colors: accent, accent2, accent3, ink, paper, light, panel, mute."""
from cardlib import *

# una targeta petita: una etiqueta i una paraula gran
# im, d = canvas(300, 250); kicker(d, 24, 44, "L'etiqueta"); text(d, 24, 130, "Paraula", 58); save(im, "nom_targeta")

# una llista que creix un element per pla, sobre el mateix llenç, perquè els elements es fonguin al seu lloc
# ELEMENTS = ["Primer", "Segon", "Tercer"]
# for n in range(len(ELEMENTS) + 1):
#     im, d = canvas(820, 236); kicker(d, 26, 44, "Els passos"); x = 26
#     for t in ELEMENTS[:n]: x = pill(d, x, 66, t) + 12
#     source(d, 26, 214, "Font: nom · mes any"); save(im, f"llista_{n}")

# una captura real de caps/raw/, retallada, amb una zona privada difuminada (caixes en píxels de la mateixa captura)
# real("captura.png", (0, 0, 1024, 785), "pagina", blur=[(120, 240, 330, 470)])
