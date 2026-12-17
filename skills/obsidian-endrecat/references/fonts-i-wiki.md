# El circuit de fonts i wiki

Aquest circuit ve de la idea de «LLM wiki» d'Andrej Karpathy (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). Proposa'l només si a l'entrevista ha sortit que la persona recull material de fora: articles, llibres, cursos, documents, transcripcions de reunions. Si no en recull, no l'afegeixis: dues carpetes buides són desordre.

## La idea

La persona tria què entra i fa preguntes. La IA llegeix cada font una vegada i en manté al dia unes pàgines de resum enllaçades entre elles. Així el coneixement s'acumula: no cal tornar a llegir vint documents cada vegada que hi ha una pregunta.

Són tres peces:

- **Les fonts** (`‹NN›-Fonts`): el material tal com va arribar. La IA el llegeix i **no el canvia mai**. És la referència per comprovar qualsevol cosa.
- **La wiki** (`‹NN›-Wiki`): pàgines que escriu i manté la IA. Un resum per font, i una pàgina per cada persona, empresa, concepte o tema que surt a més d'una font.
- **Les normes**: l'apartat de `00-Meta/NORMES.md` que diu com es fa tot això.

A més, `‹NN›-Wiki/index.md` és el catàleg: cada pàgina de la wiki amb un enllaç i una línia que diu què hi ha. La IA el llegeix primer quan ha de respondre una pregunta, i l'actualitza cada vegada que entra una font.

## Què afegir a les normes de la bòveda

```markdown
## Fonts i wiki

- `‹NN›-Fonts` té el material original. No es canvia mai, ni el text ni el
  nom. Els adjunts van a `‹NN›-Fonts/adjunts`.
- `‹NN›-Wiki` l'escriu i el manté la IA. ‹Qui› la llegeix i pot demanar
  canvis.
- Cada pàgina de la wiki diu de quines fonts surt, amb un enllaç a
  cadascuna.

### Quan entra una font nova

1. Llegeix-la sencera i explica a ‹qui› els punts principals.
2. Proposa què canviaria a la wiki: la pàgina de resum nova i quines
   pàgines existents s'haurien de tocar. Espera el sí.
3. Escriu el resum, actualitza les pàgines i `index.md`.
4. Apunta-ho a `00-Meta/registre.md`.

Una font cada vegada, si no es demana el contrari.

### Quan hi ha una pregunta

Llegeix `index.md`, després les pàgines que toquin, i respon dient de
quines pàgines i fonts surt la resposta. Si la wiki no ho diu, digues-ho;
no ho completis de memòria. Si la resposta val la pena, proposa guardar-la
com a pàgina nova.
```

Fixa't que la regla zero es manté: la IA proposa què canviarà a la wiki i espera el sí. Si la persona, un cop s'hi ha acostumat, vol que les pàgines de la wiki s'actualitzin sense preguntar cada vegada, s'ha d'escriure així a les normes, amb les seves paraules, i val només per a la carpeta de la wiki.

## Què hi afegeix el guardià

Si la bòveda té aquest circuit, afegeix a la llista del guardià:

- Fonts que no tenen pàgina de resum a la wiki.
- Pàgines de la wiki que no diuen de quina font surten.
- Pàgines de la wiki que no són a `index.md`.
- Pàgines que es contradiuen entre elles, o que una font més nova ha deixat antigues.

## El que cal dir a la persona

- La wiki és un resum fet per una IA. Per a una dada concreta (una xifra, una data, una cita), la font original mana.
- Processar una font demana temps i ús de la IA. Val la pena amb material que consultarà més d'una vegada, no amb tot el que llegeix.
- Per guardar articles d'internet com a notes hi ha l'extensió Obsidian Web Clipper. Instal·lar-la és cosa seva; tu no instal·les res.
