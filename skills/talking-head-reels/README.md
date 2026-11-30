# talking-head-reels

Et graves dient un guió, amb totes les repeticions, pauses i errors que vulguis. Dones el fitxer a la IA. Et torna un reel acabat i el seu fitxer de subtítols.

Què té el reel acabat:

- **Zero silencis.** Es talla cada pausa, entre frases i dins de les frases.
- **Només les preses bones.** La IA llegeix totes les preses i es queda la neta de cada línia.
- **Mirada a càmera.** Els moments en què mires cap a un costat es tallen o es tapen.
- **Subtítols** incrustats, amb la paraula que s'està dient ressaltada.
- **Títols amb paraules clau darrere del cap**, no enganxats al damunt teu.
- **Un zoom a cada tall**, per donar ritme.
- **Targetes i captures de pantalla reals** que suren a l'habitació, darrere teu.
- **Una targeta final** amb el teu nom i la teva adreça.
- **El teu estil.** Els teus colors, tipografies i logotip, definits un cop i iguals a tots els vídeos.

## Com va

1. Dones la gravació a la IA i li demanes que n'editi un reel.
2. El primer cop, instal·la les eines (uns 10 minuts) i et demana el nom, l'adreça, els colors, el logotip i l'idioma.
3. Transcriu totes les preses, tria la millor de cada línia i talla les pauses.
4. Et fa fins a quatre preguntes: paraules que no ha entès, què han d'ensenyar les targetes, la frase de la targeta final.
5. Renderitza el vídeo i revisa la seva pròpia feina fotograma a fotograma.
6. Reps un `.mp4` (1080×1920, 30 fps) i un `.srt`.

Compta una hora per vídeo. La major part és renderitzat, que no necessita res de tu.

## Què necessites

- **Una IA que pugui executar ordres i mirar imatges** durant una bona estona. Nosaltres fem servir Claude: l'aplicació de Claude amb execució de codi, i Claude Code.
- **Linux o macOS.** Python 3.9 o més nou, i uns 2 GB de disc lliures.
- **En un Mac, [Homebrew](https://brew.sh)**, perquè la IA et pugui instal·lar ffmpeg.
- **Una gravació que encaixi amb el format:** una sola persona, de cara a la càmera, en vertical, amb un fons força net.

## Instal·lació

**Claude Code**

```bash
git clone https://github.com/quatre-rius/claude-skills.git
mkdir -p ~/.claude/skills
cp -r claude-skills/skills/talking-head-reels ~/.claude/skills/
```

Així la tens disponible a tots els teus projectes. Per fer-la servir només en un projecte, copia la carpeta a `.claude/skills/` dins d'aquell projecte. Després demana:

> Edita aquesta gravació i fes-ne un reel: ~/Downloads/el-meu-video.mp4

**Aplicació de Claude**

GitHub no deixa descarregar una sola carpeta, així que: a la pàgina del repositori, clica **Code** i després **Download ZIP**; descomprimeix-lo; entra a `skills/` i comprimeix en un zip només la carpeta `talking-head-reels`. Afegeix aquest zip com a skill personalitzada a la configuració de Claude. Cal tenir activada l'execució de codi.

**Altres IA**

Dona la carpeta a la IA i demana-li que llegeixi primer `SKILL.md`.

## Què t'instal·la la IA

Tot va a `~/.talking-head-reels/` i es queda al teu ordinador. No s'instal·la res a tot el sistema, tret de ffmpeg si no el tens.

| Eina | Per a què serveix |
|---|---|
| ffmpeg | Llegir i escriure vídeo i àudio |
| Whisper turbo (amb sherpa-onnx) | Transcriure totes les preses |
| Silero VAD | Distingir la veu del silenci |
| YuNet (OpenCV) | Trobar la cara, per saber quan mires cap a un costat |
| U²-Net de segmentació de persones (amb rembg) | Retallar-te de la imatge, perquè els títols quedin darrere teu |
| Inter i JetBrains Mono | Les tipografies per defecte, fins que hi posis les teves |

La descàrrega és d'uns 1,3 GB, un sol cop. Ve de GitHub i de PyPI.

## El teu estil

La IA t'ho demana el primer cop i ho desa a `~/.talking-head-reels/brand.json`. Pots editar el fitxer a mà quan vulguis:

```json
{
  "name": "el teu nom o empresa",
  "handle": "elteuweb.cat",
  "language": "ca",
  "logo": "/cami/al/logotip-quadrat.png",
  "colors": { "accent": "#1f6feb", "accent2": "#f2c94c", "ink": "#111418", "paper": "#f5f5f2" }
}
```

El que no hi posis es queda amb un valor neutre per defecte.

## Privacitat

El kit treballa al teu ordinador. No puja la gravació enlloc. La IA que facis servir sí que veu la transcripció i fotogrames del vídeo, amb les condicions d'aquella IA.

## El que no fa

- **No és un editor de vídeo general.** Ni entrevistes, ni vídeo horitzontal, ni gravacions només de pantalla.
- **Està fet per al català.** Altres idiomes funcionen canviant `language`, però les regles de subtítols per al castellà i l'anglès són un punt de partida que no hem fet servir en vídeos reals.
- **A macOS no l'hem provat.** El fem servir cada setmana a Linux, a l'espai de treball al núvol de Claude. Si la instal·lació et falla al Mac, obre una incidència amb l'error.
- **Windows no està suportat.** Potser funciona amb WSL; no ho hem provat.
- **No és ràpid.** Uns 1,3 segons per fotograma en una màquina de 2 nuclis.

## Més

- Les instruccions que llegeix la IA són a [SKILL.md](SKILL.md).
- Dues feines d'exemple completes són a [examples/](examples).
- Com instal·lar qualsevol skill d'aquest repositori i on dir-nos problemes: el [README general](../../README.md).
