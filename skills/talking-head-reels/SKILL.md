---
name: talking-head-reels
description: Edita una gravació en brut d'una persona parlant a càmera (diverses preses, pauses, mirades cap a un costat) i en fa un reel vertical acabat - zero silencis, mirada a càmera, títols darrere del cap, subtítols paraula a paraula, zoom a cada tall, targetes flotants i targeta final. S'instal·la les eines tot sol. Fes-la servir quan et demanin editar, tallar o subtitular un vídeo de bust parlant, un reel, un Short o un TikTok.
---

# Reels de bust parlant

Una persona es grava amb el mòbil dient un guió curt, normalment amb dues, tres o quatre preses de cada línia, i amb pauses, arrencades en fals i mirades cap a un costat entremig. Tu converteixes aquest fitxer en brut en un reel vertical de 45 a 65 s (1080×1920, 30 fps) amb talls ràpids, subtítols incrustats, títols que queden darrere del cap de qui parla, targetes que suren a l'habitació darrere seu i una targeta final amb la marca.

Un conjunt d'eines a la carpeta `kit/` d'aquesta skill fa les mesures i el renderitzat. Tu prens totes les decisions i mires cada imatge que produeix una comprovació abans de continuar. Quan no estiguis segur d'una paraula, d'una presa o d'una dada, digues-ho i pregunta.

Aquesta skill l'ha creada [Quatre Rius](https://quatrerius.cat) per als seus propis reels i és el procés que fan servir cada setmana.

Parla amb l'usuari en el seu idioma. Els programes del kit escriuen els seus missatges en anglès; les cites d'aquests missatges es deixen tal com surten.

## El que no és

- No és un editor de vídeo general. Fa un sol format: una persona, de cara a la càmera, en vertical, amb un fons prou net perquè la màscara de la persona funcioni.
- No és instantani. La instal·lació descarrega uns 1,3 GB un sol cop. Un vídeo demana una hora, la major part de renderitzat sense atenció (uns 1,3 s per fotograma amb 2 CPU).
- Necessita un agent que pugui executar ordres de terminal i Python durant estones llargues i mirar imatges. Linux i macOS. Windows només amb WSL, sense provar.

## Els estàndards (innegociables)

1. **Zero silencis, talls ràpids.** Fora totes les pauses, entre frases i dins de les frases. Una pausa tallada deixa uns 0,06 s. No pot quedar cap buit de més de 0,15 s, tret d'una pausa que hagis hagut de conservar per culpa dels parpelleigs.
2. **Mirada a càmera.** Qualsevol moment en què la persona mira cap a un costat es talla o es tapa.
3. **Títols amb paraules clau darrere del cap**, alts dins del quadre, sempre amb la mateixa tipografia i els mateixos colors.
4. **Subtítols incrustats** a la part baixa de la pantalla, amb la paraula que s'està dient ressaltada.
5. **Zoom endavant i enrere a cada tall**, per donar ritme.
6. **Pantalles o targetes on ajudin**, surant a l'habitació darrere de qui parla.
7. **Res de privat és mai llegible.** Difumina noms, correus, telèfons i dades de clients a totes les captures.
8. **Revisa el text en pantalla** en l'idioma del vídeo (en català: l·l, accents, apòstrofs). Cada xifra, data o afirmació en pantalla es comprova amb una font en viu el mateix dia de l'edició, perquè el text incrustat no es pot corregir després.
9. **Un sol estil.** Els colors, les tipografies i el logotip surten de `brand.json` i són els mateixos a tots els vídeos.

## Instal·lació (un cop per màquina, uns 10 min)

Fes-ho tot tu. L'usuari no hauria d'haver d'instal·lar res a mà.

1. **Troba la carpeta d'aquesta skill** (la que conté aquest fitxer). En direm `<skill>`.
   - Si no hi ha `<skill>/kit/setup.sh`, la skill s'ha instal·lat només amb aquest fitxer. Baixa el kit del repositori públic:
     `mkdir -p ~/.talking-head-reels && git clone --depth 1 https://github.com/quatre-rius/claude-skills ~/.talking-head-reels/claude-skills`
     (si la carpeta ja hi és, actualitza-la amb `git -C ~/.talking-head-reels/claude-skills pull`). A partir d'aquí, `<skill>` és `~/.talking-head-reels/claude-skills/skills/talking-head-reels`.
   - Sense git: `mkdir -p ~/.talking-head-reels && curl -fsSL https://github.com/quatre-rius/claude-skills/archive/refs/heads/main.tar.gz | tar -xz -C ~/.talking-head-reels`, i `<skill>` és `~/.talking-head-reels/claude-skills-main/skills/talking-head-reels`.
2. **Executa l'instal·lador:** `bash <skill>/kit/setup.sh`
   - Instal·la a `~/.talking-head-reels/`: un entorn de Python, els models, les tipografies i un llançador.
   - Acaba amb `kit ready` o amb una llista `missing: ...` del que falta. Arregla el que falti i torna'l a executar; només descarrega el que encara no hi és.
   - `WITH_SMALL=1 bash <skill>/kit/setup.sh` també baixa Whisper small, una segona opinió per a paraules dubtoses.
3. **A partir d'aquí, crida tots els programes del kit amb el llançador:** `~/.talking-head-reels/reel <programa> [arguments]`, des de la carpeta de la feina.

Què s'instal·la:

| Eina | Per a què serveix | Origen |
|---|---|---|
| ffmpeg, ffprobe | Descodificar, codificar, processar l'àudio | apt a Linux, Homebrew a macOS |
| sherpa-onnx + Whisper turbo | Transcripció de totes les preses | PyPI, GitHub |
| Silero VAD | Veu o silenci, cada 8 ms | GitHub |
| YuNet (OpenCV) | Punts de la cara, per saber cap on està girat el cap | GitHub |
| rembg + U²-Net de segmentació de persones | La màscara de la persona, perquè títols i targetes quedin darrere seu | PyPI, GitHub |
| Pillow, NumPy, SciPy, soundfile, matplotlib | Dibuixar, mesurar, imatges de comprovació | PyPI |
| Dues tipografies | Títols i subtítols; etiquetes | Google Fonts a GitHub |

Si l'instal·lador no pot instal·lar ffmpeg (un Mac sense Homebrew, un Linux sense permisos d'administrador), digues a l'usuari l'ordre que ha imprès i espera. A macOS la instal·lació no l'han provada els autors: si un paquet falla, ensenya l'error exacte a l'usuari.

### El fitxer de marca (un cop)

Demana aquestes dades a l'usuari, en un sol missatge, i escriu `~/.talking-head-reels/brand.json`. El que no et doni es queda amb el valor neutre de `<skill>/kit/brand.default.json`.

```json
{
  "name": "el teu nom o empresa",
  "handle": "elteuweb.cat o @usuari",
  "language": "ca",
  "logo": "/cami/absolut/logotip-quadrat-transparent.png",
  "colors": { "accent": "#1f6feb", "accent2": "#f2c94c", "accent3": "#8b5cf6",
              "ink": "#111418", "paper": "#f5f5f2", "light": "#ffffff", "panel": "#e9e9e4", "mute": "#7a7d82" },
  "fonts": { "display": { "file": "LaMevaLletra[wght].ttf", "url": "https://.../LaMevaLletra%5Bwght%5D.ttf" },
             "mono":    { "file": "LaMevaMono-Bold.ttf",   "url": "https://.../LaMevaMono-Bold.ttf" } }
}
```

- **`language`** és l'idioma parlat, amb el codi de Whisper (`ca`, `es`, `en`, `fr`…). El català és el valor per defecte i l'idioma amb què s'ha construït i provat el kit. El castellà i l'anglès tenen unes regles de subtítols inicials a `kit/lang.py`; la resta d'idiomes funcionen amb regles genèriques. En qualsevol idioma que no sigui el català, llegeix amb més cura els grups de subtítols del pas 7.
- **`accent`** pinta el títol del ganxo, la paraula ressaltada dels subtítols i la targeta final. **`accent2`** és el segon color dels títols. **`ink`** i **`paper`** són els neutres fosc i clar.
- **`handle`** surt en una píndola petita a dalt a l'esquerra i a la targeta final. Deixa'l buit si no vols píndola.
- **`logo`**: un PNG quadrat amb fons transparent. Sense logotip, el kit dibuixa un punt.
- **Tipografies**: per a `display` va millor una tipografia variable (el kit n'ajusta el pes). Amb una d'estàtica, apunta al fitxer de la negreta. Després de canviar tipografies, torna a executar l'instal·lador perquè les descarregui.
- Un `brand.json` dins d'una carpeta de feina passa per davant del global, només per a aquell vídeo.

## Flux de treball

Fes una llista de tasques amb aquests passos. Cada vídeo té la seva carpeta de feina. Crea-la amb `~/.talking-head-reels/reel new ~/reels/<slug>` i executa totes les ordres des de dins. Conté:

- `src/raw.mp4`: la gravació
- `job.py` i `cards.py`: les teves decisions per a aquest vídeo
- `caps/` (imatges de les targetes), `work/` (fitxers intermedis) i `out/` (el reel acabat)

A partir d'aquí, `reel` vol dir `~/.talking-head-reels/reel`. Escriu el camí sencer a cada ordre: les variables de la terminal poden no conservar-se entre ordres.

### 1. Agafa la gravació

- Copia o enllaça el fitxer de l'usuari a `src/raw.mp4`. No editis ni moguis mai l'original.
- Comprova'l amb `ffprobe`. Hauria de fer 1080×1920 un cop girat (els mòbils sovint desen 1920×1080 amb rotació 90; ffmpeg l'aplica). El kit sempre descodifica a 30 fps. Una gravació d'una altra mida s'escala i es retalla pel centre a 1080×1920 automàticament; digues-ho a l'usuari, perquè canvia l'enquadrament.
- Si el cap de la persona toca la part de dalt del quadre, no hi ha lloc per als títols. Posa `INSET = 300` a `job.py`: la imatge baixa a amplada completa i la paret es continua per sobre.

### 2. Analitza: `reel prep all` (uns 7 min per cada 4 min de gravació)

Escriu:
- `src/audio.wav`
- `work/vadprob.npy`: probabilitat de veu cada 8 ms
- `work/gaze.npy`: una fila per fotograma, `[frame, yaw, pitch, score]`. `yaw` és el gir del cap. De cara a l'objectiu és entre +0,02 i +0,06, i un gir visible és a més de 0,12 de la mediana. Fotograma = segons × 30.
- `work/coarse.json`: cada tros de veu amb el text de Whisper, repeticions incloses

### 3. Tria les preses i escriu job.py

Llegeix `work/coarse.json` de dalt a baix. Per a cada línia del guió, tria una presa que sigui:
- completa i fluida, sense entrebancs ni tornades a començar;
- mirant a l'objectiu de principi a fi: `yaw` dins de ±0,12 de la mediana a `work/gaze.npy`. Quan la línia ja és a `P`, `reel qc line N` en dibuixa el so, la probabilitat de veu i el gir;
- normalment l'última presa completa, perquè la gent repeteix fins que surt bé, tret que una d'anterior sigui clarament millor.

Mantén les línies en l'ordre del guió i deixa fora els comentaris i els ganxos repetits.

Omple `job.py` (la plantilla ja és a la carpeta de feina; a `<skill>/examples/` hi ha dues feines completes). `P` té una tupla per línia, `(start, end, text, opts)`:
- **`start`, `end`**: l'inici del primer tros de la presa i el final de l'últim a `coarse.json` (una presa amb una pausa de més de 0,35 s ocupa diversos trossos).
  - Els 0,25 s d'abans de `start` han de ser silenci, no la presa anterior.
  - La presa següent ha de començar més de 0,05 s després de `end`.
- **`text`**: exactament les paraules que es diuen en aquella presa, ben escrites i amb tota la puntuació.
  - Les comes, `?`, `:` i `.` marquen els talls dels subtítols i el temps de cada paraula.
  - Escriu bé els noms propis i de productes.
  - Escriu els números tal com han de sortir en pantalla.
  - No et refiïs mai de l'ortografia de Whisper.
- **Paraules dubtoses**: `reel prep takes 120.5-124.0 130.0-133.2` torna a transcriure aquestes finestres. Si encara dubtes, pregunta.
- **`opts`**:
  - `{"start": t}` força l'inici, per saltar un quequeig.
  - `{"hard_end": t}` atura la línia abans d'un soroll o de la presa següent.

### 4. Pregunta un sol cop

Abans de construir la part visual, fes a l'usuari quatre preguntes com a màxim, cadascuna amb l'opció recomanada primer:
- paraules que no has pogut resoldre;
- el pla visual, per exemple «Targetes de marca (Recomanat)», «Captures reals + targetes» o «Només títols», dient què ensenyaria cada targeta;
- la frase de la targeta final i la seva etiqueta;
- les últimes línies, si les preses són diferents.

Si ningú respon perquè l'execució és desatesa, agafa les opcions recomanades, digues-ho al principi de l'informe i continua.

### 5. Talla: `reel cuts`

Imprimeix:
- les vores de cada línia;
- cada pausa que ha tret (de 0,13 s o més);
- els intervals `HEAD TURNED` (un gir de més de 0,14 respecte de la mediana; `qc gaze` del pas 7 és més estricte, a 0,12).

Després mira tres imatges:
- **`reel qc edges start`** escriu `work/qc_edges_start.png`. La línia vermella ha de quedar just abans de la primera pujada d'energia, sense cap respiració al davant.
- **`reel qc edges end`.** La línia vermella ha de quedar just després de l'última energia, amb les consonants finals i les explosions (t, k, p, s) a dins.
- **`reel qc edges cuts`.** Cada franja cian ha de cobrir només silenci, mai un tros de síl·laba.

Per arreglar una vora dolenta, fes servir `opts` o tria una altra presa. No conservis ni retallis mai una vora perquè Whisper «té» la paraula: Whisper sent finals tallats que no hi són.

Qualsevol canvi a `P` vol dir executar, en aquest ordre: `reel cuts`, `reel segwords`, `reel build` i després `reel render headtop`. Si no, `build` fa servir sense avisar el repartiment de paraules antic.

Si `HEAD TURNED` cau dins de la veu, tria una altra presa. Si no n'hi ha cap de neta, tapa el gir amb un desplaçament de la imatge (pas 7) o amb un panell, i digues-ho a l'usuari.

### 6. Paraules per segment: `reel segwords`

Imprimeix cada segment (`seg0`, `seg1`…) amb el text de Whisper i marca les línies amb `UNRESOLVED` o `monotonic=False`. Per a cadascuna:
- decideix a quin segment hi ha la paraula, pel sentit i per on cauen les pauses, perquè Whisper repeteix i s'inventa paraules als finals de segment;
- afegeix `OVERRIDE[(línia, "paraula", paraula_següent_o_None)] = segment`. La paraula ha de coincidir exactament amb `P`, puntuació i majúscules incloses (`"ChatGPT,"`). Amb `None` com a paraula següent, s'aplica a totes les aparicions d'aquella paraula a la línia.

### 7. Construeix i revisa els talls: `reel build`

Imprimeix els segments (temps de sortida, temps d'origen, zoom), els grups de subtítols i els títols.

**Grups de subtítols.** Cada grup hauria de:
- tenir 25 caràcters com a màxim;
- no acabar mai en una paraula funcional (de, la, el, que, i…);
- mantenir junts els noms, i els números amb les seves unitats.

Arregla'ls amb parelles `GLUE` i recomptes de síl·labes `SPECIAL` (per a números, sigles i noms estrangers), i torna a construir. Les parelles GLUE coincideixen amb les paraules tal com estan escrites a `P`, puntuació inclosa. Les claus de SPECIAL són la paraula en minúscules amb la seva puntuació (`"66.": 4`). Les paraules que surten a tots els vídeos (el nom de qui parla, l'empresa) van a `brand.json`, a `glue` i `special`. `build` avisa de qualsevol clau d'OVERRIDE o PIC_START que no coincideix amb res.

**Ulls als talls.** Executa `reel qc eyes`, que escriu `work/qc_eyes.jpg`: una fila per tall, 3 fotogrames abans i 6 després, amb un espai que marca el tall.
- Al costat d'entrada de cada tall, els ulls han d'estar oberts i mirant a l'objectiu. La gent parpelleja al començament de la majoria de frases.
- **Parpelleig d'entrada.** Posa `PIC_START[(línia, seg)]` al segon d'origen on ha de començar la imatge d'aquell segment, d'1 a 5 fotogrames després del so; el pla anterior s'aguanta durant la primera síl·laba. Troba el primer fotograma amb els ulls oberts amb `reel qc eyesat etiqueta:t0:t1` (els fotogrames van etiquetats en segons d'origen). També pots començar la imatge uns fotogrames *abans* del so si aleshores té els ulls oberts. Més d'uns 5 fotogrames es nota com a desajust dels llavis.
- **Parpelleig de sortida.** Cap problema: tallar en un parpelleig queda natural.
- **Parpelleig a banda i banda d'una pausa, sense cap fotograma net.** Conserva aquella pausa amb `MERGE.add((línia, seg))`, que uneix el segment `seg` amb el següent.
- **Números de segment.** MERGE fa servir els números que imprimeix `segwords` (`seg0`, `seg1`…, abans de qualsevol unió). OVERRIDE i PIC_START fan servir la numeració que imprimeix `build` (`L03.1` és la línia 3, segment 1), comptada després de les unions. Per tant, afegir un MERGE renumera els segments posteriors d'aquella línia per a OVERRIDE, PIC_START i les àncores `"@j"`.

**Mirada.** Executa `reel qc gaze`. Llista cada tram fora d'eix que veurà l'espectador. Un o dos fotogrames solts no són problema; arregla qualsevol cosa més llarga.

**Pauses que queden.** Executa `reel qc cuts`. Llista cada pausa de 100 ms o més que encara hi ha a l'edició, i els fotogrames al voltant de cada tall. Només hi hauria d'haver pauses de MERGE i unions de línia de fins a 0,15 s.

Torna a construir després de cada canvi a `job.py`.

### 8. La part visual

**Títols** (`TITLES`)
- El ganxo va a la línia 0: una sola línia, en `accent`, gran.
- Afegeix de 3 a 5 títols amb paraules clau als moments forts. Cadascun té dues línies, `ink` i després `accent`.
- Si la persona acaba amb una crida a l'acció, acaba amb ella com a títol, amb les seves paraules exactes i durada `"end"`. Si no n'hi ha, el reel acaba a l'última línia sense títol.
- Escriu els títols en majúscules, amb uns 18 caràcters per línia com a màxim.
- Un títol comença a la seva paraula i dura fins al final de la línia, tret que hi posis una durada en segons.

**Targetes**
- Ensenya el que la persona anomena: les eines, els passos, la llista, els números, la comparació.
- Escriu `cards.py` amb les funcions de targetes (`from cardlib import *`; els exemples les fan servir totes) i executa `reel cards` cada cop que canviï.
- Dibuixa en píxels de quadre. `canvas(300, 250)` fa una targeta petita i `canvas(820, 210)` una llista ampla. Les targetes es desen a `caps/` a resolució 3×.
- Construeix una llista afegint un element per pla, sobre el mateix llenç, perquè els elements es fonguin al seu lloc.
- Tota targeta amb dades porta una línia `source()`.

**Pantalles reals**, quan la prova ajuda (una taula de resultats, una aplicació)
- Captura-les com et permeti el teu entorn: una eina de navegador, una captura de pantalla o un fitxer que et doni l'usuari.
- Posa la captura a `caps/raw/` i retalla-la amb `real()`.
- Difumina qualsevol cosa privada amb `blur=[caixes]`.
- Varia els visuals dins d'un vídeo: algunes targetes, algunes pantalles reals. Les pantalles reals de l'aplicació o del prompt de què es parla convencen més que les targetes dibuixades.

**Llocs**
- Executa `reel qc silhouette 12.0,30.5` amb els segons de sortida on es veuran panells. Tenyeix la persona de vermell i dibuixa els llocs de `SPEC`.
- Comprova els dos nivells de zoom, perquè el cap es mou de l'un a l'altre.
- Els panells queden *darrere* de la persona: la seva màscara s'hi posa al damunt. Res d'essencial pot caure on en aquell moment hi ha el cap o les espatlles.
- Llocs que han funcionat amb una persona centrada (mesura els teus amb `qc silhouette`):

  | Lloc | Valors |
  |---|---|
  | Sobre el cap, ample | `cx=540, top=230-280, maxw<=820, maxh 210-400` |
  | A l'esquerra o a la dreta del cap | `cx=205` / `cx=875`, `top=300`, 320×267 |
  | Columnes altes darrere les espatlles | `cx=228` / `cx=852`, `top=330`, 370×640 |
  | Paret lliure a un costat | `cx=890, top=280`, 310×540 |

- Els panells laterals s'inclinen cap al centre: `ry` de 12 a 18 a l'esquerra, de −12 a −18 a la dreta, 0 al mig.
- Els títols i els panells comparteixen l'espai de sobre el cap. No hi ensenyis mai tots dos alhora: mou el panell a un lloc lateral o posa'l entre títols.
- Un objecte fix a la paret on van els títols (un llum, un quadre) es pot esborrar amb `HIDE = [(x0, y0, x1, y1)]`, en píxels del quadre d'origen.

**Temps dels panells** (`SPEC`; la sintaxi completa és al comentari inicial de `kit/panels.py`)
- Ancora cada temps a una paraula dita.
- Entra a l'inici de la línia `(línia, "^", -0.02)` o en un tall de segment `(línia, "@1", 0)`.
- Surt al tall de la línia següent, `(línia, "$", 0)`.
- Una píndola `kind="token"` que viatja entre targetes explica un flux (mira l'exemple `on-van-les-dades`).
- Un `kind="halo"` posa una imatge clara sobre fosc, com un graf, brillant darrere del cap.
- Una captura de pantalla pot desplaçar-se a poc a poc de la caixa de retall `a` a la `b`, ensenyar un cursor i difuminar una zona, tot en píxels de la mateixa captura:

  ```python
  dict(t=(2, "^", -0.02), img="02_sidebar", a=(40, 40, 330, 400), b=(40, 60, 330, 420),
       cursor=[(0.04, 300, 250, 0), (0.34, 150, 326, 1)], blur=[(126, 250, 330, 470)])
  ```

  Cada clau del cursor és `(segons des de l'inici del pla, x, y, clic)`.

**Dades**
- Comprova cada número, nom i data d'una targeta amb la font en viu el mateix dia de l'edició.
- Qui parla pot arrodonir. Les targetes ensenyen el que s'ha dit, amb la línia de font. Una captura real ensenya el valor exacte.

**Targeta final**
- `CARD_KICKER`: el tema en majúscules.
- `CARD_TITLE`: una frase descriptiva, de 3 línies com a màxim.
- `CARD_TOOLS`: normalment `""`.
- El nom i l'adreça de sota surten de `brand.json`.

### 9. Mira abans de renderitzar

- **`reel render headtop`** (uns 3 min) col·loca cada títol per sobre del cap mesurat. Torna'l a executar després de cada `build`.
- **`reel render stills 3.0s,12.5s,...`** compon els fotogrames que li dius a `work/stills.jpg` (`FULL=1` també desa fotogrames a mida completa). Inclou-hi cada títol, cada moment amb panell i el camí de la píndola, i comprova que:
  - cada títol és sencer i es llegeix per sobre del cap (l'última línia pot quedar una mica darrere dels cabells);
  - cap panell tapa res d'essencial;
  - els subtítols caben en una línia;
  - no es veu res de privat;
  - l'ortografia és correcta.
- **`reel render card`** escriu els fotogrames de la targeta final a `work/card_*.jpg`. Mira'ls.
- **`reel render preview T0 T1`** és opcional. Renderitza un passatge carregat, amb so, a `work/preview.mp4`.

### 10. Renderitza

- Executa `(reel render body && reel render tail && reel render final) > work/render.log 2>&1` com una sola ordre en segon pla i espera que acabi. Un reel de 50 s va trigar uns 35 min amb 2 CPU.
- Si el renderitzat s'interromp, torna a executar la mateixa ordre. `body` conserva els blocs de 300 fotogrames acabats d'una edició que no ha canviat, i torna a començar tot sol quan han canviat `job.py`, les targetes, el `build` o la col·locació dels títols.
- Segueix el progrés amb `tail -3 work/render.log` i els fitxers de `work/chunks/`.

`final` escriu:
- `work/NOM-master.mp4`, el màster;
- `out/NOM.mp4`, una codificació en dues passades d'uns 28 MB com a màxim (`TARGET_MB=20 reel render final` per a un fitxer més petit);
- `out/NOM.srt`, els subtítols.

### 11. Comprovacions finals

- **`reel qc pauses`**: només hi hauria d'haver pauses de MERGE (uns 0,17 s com a màxim) i unions de línia de fins a 0,15 s.
- **`reel qc gaze`**: cap tram nou fora d'eix.
- **`reel qc asr`** torna a transcriure el fitxer acabat línia per línia. Les línies marcades amb `>>` demanen el teu criteri: Whisper sent malament noms i contraccions. Una línia està malament només si de veritat hi falta una paraula, n'hi ha una de doblada o una de tallada.
- **`reel qc frames 1,10,20,...`**: mira els fotogrames acabats.
- **ffprobe**: 1080×1920, 30 fps, àudio AAC.

### 12. Entrega

Dona a l'usuari `out/NOM.mp4` i `out/NOM.srt`, desats on t'hagi dit. No sobreescriguis mai un fitxer existent sense un sí. Després respon en 3 a 5 línies:
- la durada del reel;
- què hi ha en pantalla;
- la pausa més llarga que queda, i per què s'ha quedat;
- qualsevol cosa incerta.

## Referència d'ofici

El que fa el kit, perquè en puguis jutjar el resultat:

- **Imatge**: 1080×1920 a 30 fps, amb un etalonatge lleuger (contrast 1,06, saturació 1,12) i una mica de nitidesa. El zoom alterna 1,00 i 1,10 per segment, ancorat al 35 % de l'alçada, i avança un 1,2 % dins de cada segment.
- **Talls**: les vores de la veu tenen 0,02 s abans i 0,05 s després. Les pauses de 0,13 s o més es treuen, deixant 0,04 s després de la veu i 0,02 s abans de la següent. Els talls d'àudio es fonen en 6 ms.
- **Àudio**: passaalts a 80 Hz, passabaixos a 15 kHz, −1,5 dB a 200 Hz, +2 dB a 3,5 kHz, un compressor 3:1 a −20 dB, i volum normalitzat a −14 LUFS amb pics a −1,5 dB.
- **Subtítols**: la tipografia `display` amb pes 800 i 68 px, que es redueix fins a 50 px per cabre en 840 px. Text `paper` sobre una píndola `ink`, amb la paraula que s'està dient en `accent` i una mica més gran, centrat a y = 1460.
- **Títols**: la tipografia `display` amb pes 800, centrada, tan gran com càpiga (fins a 240 px, mai per sobre de y = 268). L'última línia trepitja la part de dalt del cap un 18 % de la seva alçada i es dibuixa darrere de la persona. Apareixen en 0,28 s i s'esvaeixen en 0,18 s.
- **Píndola de marca**: el logotip i l'adreça amb la tipografia `mono`, a dalt a l'esquerra. S'aparta mentre hi ha panells en pantalla.
- **Panells**: finestres de vidre (vora, reflex, ombra, barra) en perspectiva, amb una inclinació i un balanceig suau. Entren en 0,38 s i surten en 0,24 s; els plans es fonen en 0,26 s.
- **Final**: una cortina circular sobre els últims 14 fotogrames cap a la targeta `accent` (cercles `accent2` i `ink`, un logotip gran i tènue que gira, l'etiqueta, la frase, i després el nom i l'adreça), que s'aguanta 2,8 s.

No editis mai el kit per a un sol vídeo. Si un programa té un error real, arregla'l, digues a l'usuari què has canviat i suggereix-li que ho comuniqui al repositori de la skill.

## Quan alguna cosa falla

| Missatge o problema | Solució |
|---|---|
| `missing: ...` al final de la instal·lació | Torna a executar l'instal·lador; si continua faltant el mateix, ensenya a l'usuari l'error que surt just a sobre. |
| `no speech between …` | Els temps de la línia a `P` no són bons. Torna a mirar `coarse.json`. |
| `set OVERRIDE for [...]` | Una paraula no té segment, o l'ordre està trencat. Afegeix o arregla l'OVERRIDE. |
| `line N segment J has no words` | Un OVERRIDE ha tret totes les paraules d'aquell segment, o un tall ha caigut dins d'una paraula. Arregla l'OVERRIDE o fes MERGE del segment. |
| `TITLES: no word containing …` | La paraula del títol no és en aquella línia. Revisa l'ortografia, els accents i la puntuació. |
| `WARNING: OVERRIDE … matches no word` o `PIC_START … matches no segment` | La clau ha quedat antiga. Fes servir la paraula exacta amb la seva puntuació, i els números de segment de després del MERGE. |
| `caps/NAME.jpg is missing` | Executa `reel cards`, o copia-hi la captura. |
| `note: output … jumps back in the recording` | Només informa: una presa es fa servir fora de l'ordre de gravació, i el renderitzador ho gestiona. |
| `decoder ran short` | Un temps passa del final del clip. |
| `title [...] never fits 960 px` | Escurça el títol. |
| Els títols o els subtítols es veuen malament després de canviar tipografies | El fitxer de la tipografia no hi és o és estàtic. Revisa els camins de `fonts` a `brand.json` i torna a executar l'instal·lador. |
| Una descàrrega falla | Tot ve de GitHub i de PyPI. Comprova l'accés de xarxa a `github.com`, `raw.githubusercontent.com`, `media.githubusercontent.com` i `pypi.org`. |
