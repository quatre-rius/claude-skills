---
name: consell
description: Passa una decisió difícil per un consell de cinc assessors que la miren des d'angles diferents, es revisen entre ells de manera anònima i acaben amb un veredicte i un primer pas. Fes-la servir quan diguin «passa-ho pel consell», «convoca el consell», «posa-ho a prova», «fes-ne un debat», o quan presentin una decisió real amb opcions i conseqüències («no sé si fer A o B», «estic dubtant entre…», «què faries tu?»). No la facis servir per a preguntes amb una sola resposta, per escriure textos ni quan algú només demana un consell senzill.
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
- els fitxers o documents de context del projecte on treballes (qui és, què fa, a qui ven, quines limitacions té, decisions anteriors, números);
- resultats d'un consell anterior sobre el mateix tema, si n'hi ha.

Després escriu la **pregunta del consell**, neutra, amb:

1. la decisió o la pregunta;
2. el context que ha donat la persona;
3. el context que has trobat (etapa del negoci, clients, limitacions, números);
4. què hi ha en joc.

No hi posis la teva opinió i no la decantis cap a cap resposta. Si la pregunta és massa vaga per treballar-hi («passa pel consell el meu negoci»), fes una sola pregunta per aclarir-la i continua.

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

### 3. Revisió anònima, alhora

Aquest pas és el que fa que el consell sigui més que preguntar cinc vegades.

Recull les cinc respostes i posa'ls una lletra de la A a la E, en un ordre a l'atzar, perquè ningú no sàpiga quin assessor ha escrit cada una. Llança cinc agents nous, que reben les cinc respostes anònimes:

```
Estàs revisant el treball d'un consell de cinc assessors. Han respost aquesta pregunta:
---
[pregunta del consell]
---

Respostes:
A: [...]
B: [...]
C: [...]
D: [...]
E: [...]

Respon tres preguntes, citant les respostes per la lletra:
1. Quina resposta és la més forta, i per què?
2. Quina té el punt cec més gran, i quin és?
3. Què se'ls ha escapat a totes cinc?

Menys de 200 paraules. Directe.
```

### 4. El veredicte

Fes-lo tu, o un agent nou, amb tot el material: la pregunta, les cinc respostes amb el nom de cada assessor i les cinc revisions. El veredicte té cinc parts:

1. **On coincideix el consell.** El que diversos assessors han dit per separat. Són els senyals més fiables.
2. **On xoca.** Els desacords de veritat. No els suavitzis: explica les dues bandes i per què gent raonable no hi està d'acord.
3. **El que se'ls escapava.** El que només ha sortit a la revisió.
4. **La recomanació.** Una resposta clara, no «depèn». Pots donar la raó a la minoria si els seus arguments són millors, i dir per què.
5. **El primer pas.** Una sola cosa concreta per fer. No una llista.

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

Si l'entorn no et deixa llançar agents, fes el consell tu sol, en ordre: escriu les cinc respostes una després de l'altra sense tornar enrere per retocar-les, després la revisió i després el veredicte. Digues a la persona, en una línia, que els assessors no han estat independents i que el resultat és menys fiable que amb agents separats.

## Regles

- **Sense afalacs.** Si la persona ja ha decidit i només vol que li donin la raó, el consell probablement li dirà coses que no vol sentir. Aquesta és la gràcia.
- **No inventis dades.** Si un assessor necessita un número que no tens, que ho digui.
- **Si la decisió té conseqüències legals, fiscals, de salut o de diners importants**, digues al veredicte que el consell no substitueix una persona professional.
- **Fa servir més ús que una pregunta normal:** onze respostes en lloc d'una. No el convoquis per a coses petites.
