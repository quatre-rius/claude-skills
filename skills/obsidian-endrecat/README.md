# obsidian-endrecat

Munta la teva bòveda d'Obsidian amb Claude i la manté endreçada, sense canviar mai res sense preguntar-t'ho.

## Què fa

- **T'entrevista.** Et pregunta per què vols Obsidian i què hi vols tenir. Si és per a la feina, t'explica què és un cervell d'empresa i et fa les preguntes per muntar-lo.
- **Et proposa una estructura** de carpetes que surt de les teves respostes, no d'una plantilla, i te l'ensenya abans de crear res.
- **La crea i te l'explica:** què ha creat, com es fa servir i per què.
- **Escriu les normes de la bòveda** en un fitxer que tu pots llegir i canviar, i que qualsevol IA que hi treballi ha de seguir.
- **Si la bòveda ja té notes,** les llegeix, et proposa on aniria cadascuna i les mou per tandes, només les que aprovis.
- **Deixa un guardià programat** que un cop al dia revisa que tot sigui al seu lloc i t'avisa del que no ho és: «aquesta nota és fora de lloc, la moc aquí?».

Al final tens una bòveda amb:

```text
la-teva-boveda/
├── 00-Meta/           les normes, el mapa i el registre de canvis
├── 01-Entrada/        el que encara no has arxivat
├── 02-… 03-… 04-…     les teves carpetes, les que surtin de l'entrevista
└── 99-Per-esborrar/   el que sobra; la buides tu
```

## Com va

### Abans: prepara Obsidian i Claude

1. **Instal·la Obsidian.** Descarrega'l de [obsidian.md](https://obsidian.md) i instal·la'l. És gratuït.
2. **Crea una bòveda.** En obrir Obsidian per primer cop, tria «Create new vault» (crear una bòveda nova), posa-li un nom i tria en quina carpeta de l'ordinador es guardarà. Una bòveda és només una carpeta amb fitxers de text. Recorda on l'has posada.
3. **Instal·la l'aplicació d'escriptori de Claude** si no la tens, i entra-hi amb el teu compte.
4. **Instal·la aquesta skill** seguint els passos del [README principal](../../README.md#com-sinstalla-una-skill), a l'apartat «Aplicació de Claude».
5. **Connecta la carpeta de la bòveda a Claude.** A l'aplicació d'escriptori, obre un xat nou, clica el botó **+** i tria «Add folder» (afegir una carpeta). Tria la carpeta de la teva bòveda. Els noms dels botons poden canviar una mica d'una versió a l'altra.

Si ja tens una bòveda amb notes, salta els passos 1 i 2 i connecta la que tens.

### Després: parla amb Claude

1. Li demanes que t'ajudi a muntar la bòveda. Pots dir, per exemple:

   > Vull començar a fer servir Obsidian. Ajuda'm a muntar la meva bòveda.

   o, si ja en tens una:

   > Tinc una bòveda d'Obsidian molt desordenada. Ajuda'm a endreçar-la.

2. Et fa les preguntes, una cada vegada. Solen ser entre cinc i vuit.
3. T'ensenya l'estructura que proposa. Hi canvies el que vulguis.
4. Quan dius que sí, la crea i t'explica què ha fet.
5. Si la bòveda ja tenia notes, et recomana fer-ne una còpia abans, t'ensenya on aniria cada nota i les mou per tandes.
6. T'ofereix programar el guardià i et pregunta a quina hora.

A partir d'aquí, quan tinguis una nota nova la pots deixar a `01-Entrada` o demanar a Claude que te l'arxivi. Cada dia, el guardià et dirà si hi ha res fora de lloc, i tu respons quins punts vols que arregli.

## Què necessites

- **Obsidian** instal·lat i una bòveda creada (pot estar buida).
- **L'aplicació d'escriptori de Claude**, amb la carpeta de la bòveda connectada. Al web o al mòbil Claude no pot veure els fitxers del teu ordinador.
- Per al **guardià diari**: un pla de Claude que permeti tasques programades, l'ordinador engegat i l'aplicació de Claude oberta a l'hora de la revisió.

## Què s'instal·la

Res. Són fitxers d'instruccions. La skill no instal·la connectors d'Obsidian ni en canvia la configuració.

A la teva bòveda crea carpetes i tres fitxers dins de `00-Meta` (normes, mapa i registre), sempre després que diguis que sí.

## Privacitat

- Claude llegeix les notes de la carpeta que connectis, amb les condicions del teu compte de Claude. Connecta només la carpeta de la bòveda, no una carpeta que contingui altres coses.
- La skill no envia les notes enlloc més.
- El guardià llegeix tota la bòveda cada dia. Si hi ha notes que no vols que llegeixi una IA, no les tinguis en aquesta bòveda.
- Les notes d'Obsidian són fitxers de text sense cap protecció. No hi guardis contrasenyes, dades bancàries ni documents d'identitat.

## El que no fa

- **No canvia res sense el teu sí.** Ni crea, ni mou, ni canvia noms, ni edita.
- **No esborra mai.** El que sobra va a `99-Per-esborrar` i ho esborres tu.
- **No canvia el text de les teves notes.** Només pot proposar-ho.
- **No instal·la Obsidian ni crea la bòveda.** Ho fas tu amb els passos de dalt.
- **No funciona al web ni al mòbil,** perquè allà Claude no veu la carpeta.
- **No configura la sincronització** entre dispositius ni comparteix la bòveda amb altres persones.
- **El guardià no s'executa** si l'ordinador està apagat o l'aplicació tancada. Aquell dia se salta.

### El que no hem provat

- Bòvedes molt grans (milers de notes).
- Bòvedes sincronitzades amb iCloud, Dropbox o Obsidian Sync mentre Claude hi mou fitxers.
- Una bòveda de feina compartida entre diverses persones, cadascuna amb el seu Claude.
- Si les tasques programades amb accés a una carpeta de l'ordinador estan disponibles a tots els plans de Claude.
- Altres IA que no siguin Claude.

## D'on ve la idea

El circuit opcional de fonts i wiki s'inspira en la nota [«LLM wiki» d'Andrej Karpathy](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
