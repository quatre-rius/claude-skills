# El guardià

El guardià és una tasca programada que s'executa un cop al dia. Cada execució comença de zero: no recorda la conversa en què es va muntar la bòveda. Per això el text de la tasca ha de dir-ho tot, i les regles han de ser a la bòveda mateixa.

## El text de la tasca

Crea la tasca amb aquest text, canviant el que va entre `‹ ›` i traduït a l'idioma de la persona:

```text
Ets el guardià de la bòveda d'Obsidian que hi ha a ‹camí de la carpeta›.

1. Llegeix 00-Meta/NORMES.md sencer. Són les regles d'aquesta bòveda.
2. Revisa tota la bòveda comprovant cada punt de l'apartat «El guardià» de
   les normes. No miris dins de .obsidian ni de cap carpeta que comenci
   amb punt.
3. NO canviïs res. No creïs, no moguis, no canviïs noms, no editis i no
   esborris cap fitxer. Només llegeix.
   ‹Si la persona ho ha demanat: l'única excepció és guardar l'informe a
   00-Meta/informes/AAAA-MM-DD.md.›
4. Escriu un informe amb el format de sota i envia'l a la persona.
5. Si no pots veure la carpeta o no trobes les normes, digues-ho en una
   línia i no facis res més.

Format de l'informe:
- Si tot és al seu lloc: una sola línia que ho digui, amb quantes notes
  has revisat.
- Si no: una llista numerada. Cada punt diu què has trobat, on és, què
  proposes fer i per què, segons les normes. Si no saps on hauria d'anar
  una cosa, pregunta-ho en lloc de proposar.
- Acaba amb: «Digues-me quins punts vols que apliqui (per exemple "tots",
  "l'1 i el 3", o "el 2 posa'l a una altra carpeta"). No canviaré res
  fins que m'ho diguis.»
```

En crear la tasca:

- Ha de quedar lligada a l'ordinador de la persona i a la carpeta de la bòveda, perquè la pugui llegir.
- Pregunta l'hora. Una hora en què l'ordinador sol estar engegat i l'aplicació de Claude oberta.
- Digues-li amb una frase com han quedat els permisos de la tasca (si s'executa sola o si li demanarà aprovació cada vegada), segons el que et digui l'eina.
- Si no tens cap eina per programar tasques, no ho simulis. Digues que en aquesta sessió no es pot programar i que la revisió es pot demanar a mà: «revisa la meva bòveda».

## Com revisar

Segueix la llista de l'apartat «El guardià» de les normes de la bòveda. Si les normes i aquest document no diuen el mateix, manen les normes.

- **Carpeta equivocada.** Aplica la pregunta d'arxivar de les normes a cada nota. Marca només el que és clar. Una nota que podria anar a dos llocs no està fora de lloc.
- **Entrada.** Una nota a `01-Entrada` de fa menys d'una setmana és normal. No l'esmentis.
- **Enllaços trencats.** Un enllaç `[[nom]]` és trencat si no hi ha cap nota amb aquest nom a tota la bòveda.
- **Notes òrfenes.** Ningú les enllaça i no enllacen res. No és un error: proposa un enllaç només si n'hi ha un d'evident.
- **Duplicats.** Mateix nom o mateix contingut. No proposis mai fusionar-les tu: ensenya-les i pregunta quina es queda.
- **Normes i mapa.** Si hi ha una carpeta que no surt a les normes, pot ser que la persona l'hagi creat expressament. Pregunta si s'ha d'afegir a les normes o si s'ha de treure.

## Un informe que es pugui llegir

- **Poc i important.** Si hi ha més de deu coses, ensenya les deu més clares i digues quantes en queden. Un informe de seixanta punts no el llegeix ningú.
- **No repeteixis.** Si un punt d'ahir segueix sense resposta, agrupa'l en una línia al final («segueixen pendents 3 punts d'informes anteriors») en lloc de tornar-lo a explicar. Si es guarden informes a `00-Meta/informes/`, llegeix l'últim per saber-ho.
- **Un mateix problema, un sol punt.** «12 notes sense capçalera» és un punt amb la llista a sota, no dotze punts.
- **Paraules normals.** «Aquesta nota parla d'un client i és a la carpeta de projectes», no «incompliment de la regla 3».

Exemple:

```text
Revisió de la bòveda · 14 de gener

He revisat 212 notes. Hi ha 3 coses fora de lloc:

1. `pressupost-reforma` és a l'arrel. Parla de la reforma del pis, i
   segons les normes aniria a `04-Casa`. La hi moc?
2. `Reunió amb la Marta.md` no segueix la regla dels noms. Proposo
   `2027-01-12-reunio-marta`. Hi ha 2 notes que l'enllacen i també
   s'haurien d'arreglar.
3. A `01-Entrada` hi ha 4 notes de fa més de dues setmanes. No sé on
   van: te les ensenyo i em dius?

Digues-me quins punts vols que apliqui. No canviaré res fins que m'ho
diguis.
```

## Quan la persona respon

- Aplica **només** els punts aprovats, tal com s'han aprovat. «El 2 sí, però amb un altre nom» vol dir el nom que ella digui.
- Si la resposta no és clara («sí, endavant» quan hi havia una pregunta oberta), pregunta abans de fer res.
- Després de cada canvi, comprova que s'ha fet, apunta'l a `00-Meta/registre.md` i actualitza el mapa si cal.
- Si la persona diu que una cosa està bé com està, proposa afegir-ho a les normes perquè el guardià no ho torni a marcar. Un guardià que insisteix en coses que estan bé acaba apagat.
