---
name: consell
description: Passa una decisió difícil per un consell de cinc assessors que la miren des d'angles diferents, es revisen entre ells de manera anònima i acaben amb un veredicte i un primer pas. Fes-la servir quan diguin «passa-ho pel consell», «convoca el consell», «posa-ho a prova», «fes-ne un debat» o «vull una segona opinió de veritat», i quan algú porti una decisió de negoci o de feina amb opcions, diners o temps en joc i vulgui mirar-la a fons («no sé si fer A o B», «estic dubtant entre…», «m'hi jugo molt»). Si la decisió és important però no han demanat el consell, ofereix-lo en una línia abans de convocar-lo. No la facis servir per a preguntes amb una sola resposta, per escriure textos ni per a dubtes petits.
---

# El consell

Si fas una pregunta a una IA, tens una resposta. Pot ser bona o pot ser mediocre, i no ho pots saber perquè només n'has vist una. El consell la passa per cinc assessors que pensen de maneres molt diferents, fa que es revisin els uns als altres sense saber qui ha dit què, i acaba amb un veredicte: on coincideixen, on xoquen, què se'ls escapava, què faries i quin és el primer pas.

El mètode és el «LLM Council» d'Andrej Karpathy, adaptat: en lloc de models diferents, fem servir el mateix model amb cinc maneres de pensar diferents.

## Quan s'ha de fer servir

Per a decisions on equivocar-se costa diners, temps o oportunitats:

- «Faig un taller de 50 € o un curs de 300 €?»
- «Quina d'aquestes tres propostes de nom és més forta?»
- «Vull deixar de fer webs i fer només consultoria. Estic boja?»
- «Aquí tens el text de la meva pàgina. Què hi falla?»
- «Contracto una persona o automatitzo primer?»

No és per a:

- preguntes amb una sola resposta correcta («Quin IVA té un llibre?»);
- encàrrecs de crear alguna cosa («Escriu-me un post»);
- encàrrecs de processar («Resumeix aquest article»).

Si la pregunta no és del consell, respon-la directament i ja està.

El consell costa onze respostes en lloc d'una i triga uns minuts. Si la persona l'ha demanat pel nom, convoca'l. Si només t'ha explicat un dubte, respon-li normalment i ofereix el consell en una línia («Si vols, ho passo pel consell: cinc punts de vista i un veredicte»). Que decideixi ella si la decisió s'ho val. La resposta directa ha de ser curta: una opinió clara i el motiu, no un mini consell.

## Els cinc assessors

No són càrrecs ni personatges. Són cinc maneres de pensar que xoquen entre elles.

1. **L'advocat del diable.** Busca què fallarà. Dona per fet que hi ha un error greu i no para fins que el troba. No és pessimista: és qui et fa les preguntes que estàs evitant.
2. **El que torna a l'arrel.** No respon la pregunta tal com ve. Pregunta què s'està intentant resoldre de veritat, treu els supòsits i reconstrueix el problema des de zero. De vegades la seva millor aportació és «t'estàs fent la pregunta equivocada».
3. **El que mira lluny.** Busca el que els altres no veuen: què podria ser més gran, quina oportunitat hi ha al costat, què s'està infravalorant. El risc no és cosa seva. Pensa en què passa si surt encara millor del previst.
4. **El de fora.** No sap res de la persona, ni del seu sector, ni de la seva història. Respon només al que té davant, com ho faria un client que s'ho troba per primer cop. Veu el que per a la persona és obvi i per a la resta és incomprensible.
5. **El de dilluns al matí.** Només li importa si es pot fer i com. Deixa de banda l'estratègia i pregunta: què fas dilluns a les nou? Quantes hores costa? Quants diners? Si una idea no té un primer pas clar, ho diu.

Les tensions són volgudes: l'advocat del diable contra el que mira lluny (què pot anar malament contra què pot anar molt bé), el que torna a l'arrel contra el de dilluns al matí (repensar-ho tot contra fer-ho ja), i el de fora al mig, mantenint tothom honest.

## Com funciona

### 1. Context i pregunta

Abans de res, busca el context que faci la resposta concreta en lloc de genèrica. Dedica-hi poc temps i llegeix només dos o tres documents:

- el que la persona t'hagi adjuntat o esmentat;
- el que ja saps d'ella per aquesta conversa, per la memòria o pels documents del projecte on treballes (qui és, què fa, a qui ven, quines limitacions té, decisions anteriors, números);
- resultats d'un consell anterior sobre el mateix tema, si n'hi ha.

Després escriu la **pregunta del consell**, neutra, amb:

1. la decisió o la pregunta;
2. el context que ha donat la persona;
3. el context que has trobat (etapa del negoci, clients, limitacions, números);
4. què hi ha en joc.

Tres coses fan bona una pregunta del consell:

- **S'entén sola.** Els assessors no veuen aquesta conversa: només reben el que tu escriguis. Tot el que sàpigues i sigui rellevant ha de ser dins de la pregunta.
- **És neutra.** No hi posis la teva opinió i no la decantis cap a cap resposta. Presenta les opcions amb el mateix pes, i si la persona ja s'inclina per una, digues-ho com una dada («s'inclina per A»), no com una conclusió.
- **Porta els números que hi hagi.** Preus, hores, clients, diners disponibles, terminis. Si en falta un d'important, escriu «no ho sabem» en lloc d'estimar-lo: un assessor que treballa amb un número inventat arriba a un veredicte inventat.

Si la pregunta és massa vaga per treballar-hi («passa pel consell el meu negoci»), o hi falta la dada de què depèn tot, fes una sola pregunta per aclarir-la i continua. No converteixis el consell en un interrogatori.

### 2. Els cinc assessors, alhora

Si pots llançar agents, llança'n cinc al mateix temps, un per assessor. Fer-ho alhora importa: si van un darrere l'altre, les primeres respostes contaminen les següents.

Instrucció per a cada assessor (en l'idioma de la persona):

```
Ets [nom de l'assessor] en un consell de cinc assessors.

La teva manera de pensar: [descripció de l'assessor]

Han portat aquesta pregunta al consell:
---
[pregunta del consell]
---

Respon des de la teva manera de pensar. Sigues directe i concret. No intentis ser equilibrat: els altres assessors cobreixen els altres angles. Si veus un error greu, digues-lo. Si veus una gran oportunitat, digues-la.

Entre 150 i 300 paraules. Sense introducció.
```

### 3. Es revisen entre ells, sense saber qui ha dit què

Aquest pas és el que fa que el consell sigui més que preguntar cinc vegades.

Recull les cinc respostes i posa'ls una lletra de la A a la E, en un ordre a l'atzar, perquè ningú no sàpiga quin assessor ha escrit cada una. Treu-ne qualsevol frase que delati qui parla («com a advocat del diable…»).

Llança cinc agents nous, alhora: **un per assessor, cadascun amb la seva manera de pensar**. Cada assessor revisa les cinc respostes anònimes, la seva inclosa, sense que li diguis quina és. Que revisi cadascú des del seu angle és el que fa que les cinc revisions siguin diferents; cinc revisors idèntics tornarien cinc vegades la mateixa revisió. La primera pregunta els fa deixar de banda la resposta que més se'ls assembla, perquè, encara que no portin nom, cada assessor tendeix a reconèixer la seva i a votar-la.

```
Ets [nom de l'assessor] en un consell de cinc assessors.

La teva manera de pensar: [descripció de l'assessor]

El consell ha respost aquesta pregunta:
---
[pregunta del consell]
---

Aquestes són les cinc respostes, sense nom:
A: [...]
B: [...]
C: [...]
D: [...]
E: [...]

Revisa-les des de la teva manera de pensar. Respon tres preguntes, citant les respostes per la lletra:
1. Deixant de banda la que més s'assembla a la teva manera de pensar, quina resposta és la més forta, i per què?
2. Quina té el punt cec més gran, i quin és?
3. Què se'ls ha escapat a totes cinc?

Jutja els arguments, no l'estil. Menys de 200 paraules. Directe.
```

### 4. El veredicte

Fes-lo tu, o un agent nou, amb tot el material: la pregunta, les cinc respostes amb el nom de cada assessor i les cinc revisions. El veredicte té cinc parts:

1. **On coincideix el consell.** El que diversos assessors han dit per separat. Són els senyals més fiables.
2. **On xoca.** Els desacords de veritat. No els suavitzis: explica les dues bandes i per què gent raonable no hi està d'acord.
3. **El que se'ls escapava.** El que només ha sortit a la revisió.
4. **La recomanació.** Una resposta clara, no «depèn». Pots donar la raó a la minoria si els seus arguments són millors, i dir per què. Si la resposta depèn de veritat d'una dada que no tens, digues quina és i què recomanes en cada cas.
5. **El primer pas.** Una sola cosa concreta per fer aquesta setmana, que es pugui començar sense decidir res més. No una llista.

El veredicte no és la mitjana de cinc opinions. Tres assessors d'acord no tenen raó per ser tres: pesa els arguments, no els vots. I no hi afegeixis arguments nous teus que no hagin sortit al consell; si creus que falta alguna cosa, digues-ho a part, després del veredicte.

### 5. Presenta'l al xat

Escriu el veredicte directament a la conversa, en l'idioma de la persona, sense crear fitxers:

```
## Veredicte del consell: [tema en poques paraules]

### On coincideix
### On xoca
### El que se'ls escapava
### La recomanació
### El primer pas
```

Fes-lo fàcil de llegir, amb punts curts. Al final, ofereix en una línia ensenyar la resposta completa de cada assessor, per si la vol veure.

Desa'n la transcripció només si la persona t'ho demana.

## Si no pots llançar agents

Si l'entorn no et deixa llançar agents, el consell continua valent la pena, però l'has de fer d'una altra manera, perquè no et pots revisar a tu mateix de manera anònima.

1. **Escriu la pregunta del consell**, igual que amb agents.
2. **Escriu les cinc respostes, una després de l'altra.** Abans de cada una, torna a llegir només la pregunta i la descripció d'aquell assessor, i porta la seva manera de pensar fins al final, encara que contradigui el que acabes d'escriure. No tornis enrere per retocar cap resposta ni les facis quadrar entre elles: si les cinc acaben dient coses compatibles, has escrit una sola opinió amb cinc veus. Comença per l'advocat del diable i el que torna a l'arrel, que són els que més costa de sostenir després d'haver llegit els altres.
3. **Fes una sola revisió, a fons**, en lloc de cinc. Rellegeix les cinc respostes i respon: quin argument aguanta millor?, quin punt cec comparteixen?, què no ha preguntat ningú? Fes-la tu directament; no fingeixis cinc revisors anònims.
4. **Escriu el veredicte**, amb les cinc parts.

Digues a la persona, en una línia al començament del veredicte, que els assessors no han treballat per separat i que per això el resultat és menys fiable que amb agents independents.

## Regles

- **Sense afalacs.** Si la persona ja ha decidit i només vol que li donin la raó, el consell probablement li dirà coses que no vol sentir. Aquesta és la gràcia.
- **No inventis dades.** Si un assessor necessita un número que no tens, que ho digui. Si un assessor n'afirma un que no era a la pregunta, no el passis al veredicte com si fos un fet.
- **Una sola convocatòria.** Si la persona respon al veredicte amb una dada nova, ajusta la recomanació tu mateix. Torna a convocar el consell només si la pregunta ha canviat de veritat o si t'ho demana.
- **Si la decisió té conseqüències legals, fiscals, de salut o de diners importants**, digues al veredicte que el consell no substitueix una persona professional.
- **Fa servir més ús que una pregunta normal:** onze respostes en lloc d'una. No el convoquis per a coses petites.
