# consell

Passa una decisió difícil per un consell de cinc assessors i et torna un veredicte clar, amb un primer pas.

## Què fa

Quan tens una decisió amb conseqüències i no saps què triar, la IA:

1. **Convoca cinc assessors** que pensen de maneres molt diferents: l'advocat del diable, el que torna a l'arrel, el que mira lluny, el de fora i el de dilluns al matí.
2. **Cada un respon pel seu compte**, sense veure el que diuen els altres.
3. **Es revisen entre ells sense saber qui ha dit què**, cadascú des de la seva manera de pensar: quina resposta és la més forta, quina té el punt cec més gran, i què se'ls ha escapat a tots.
4. **En surt un veredicte:** on coincideixen, on xoquen, el que se'ls escapava, una recomanació clara i el primer pas.

## Com va

Li expliques la decisió i dius «passa-ho pel consell». Si la pregunta és massa vaga, et fa una sola pregunta. Al cap d'una estona tens el veredicte al xat.

Si li expliques un dubte important sense demanar el consell, et respon normalment i t'ofereix convocar-lo. No el convoca pel seu compte, perquè gasta força més ús.

Per exemple:

> Passa-ho pel consell: faig un taller de 50 € per a 20 persones o un curs en línia de 300 €? Els meus clients són petits negocis de Girona.

> Estic dubtant entre contractar una persona a mitja jornada o automatitzar les factures primer. Posa-ho a prova.

No és per a preguntes amb una sola resposta, ni per escriure textos, ni per resumir.

## Què necessites

- Qualsevol IA que llegeixi skills.
- Funciona millor si la IA pot llançar agents (per exemple, Claude Code), perquè els cinc assessors són independents de veritat. Si no pot, ho fa tota sola, amb una sola revisió en lloc de cinc, i t'avisa que el resultat és menys fiable.
- Com més context li donis (a qui vens, quant cobres, quant temps tens), més concret és el veredicte.

## Què s'instal·la

Res. És només un fitxer d'instruccions.

## Privacitat

El que expliques al consell ho veu la IA que facis servir, amb les condicions d'aquella IA. Pot llegir els documents de context del teu projecte si n'hi ha. No desa res si no li ho demanes.

## El que no fa

- **No pren la decisió per tu.** Et dona una recomanació i un primer pas; la decisió és teva.
- **No et dona la raó perquè sí.** Si ja has decidit i només vols validació, potser no t'agradarà el que sentiràs.
- **No substitueix un professional** en decisions legals, fiscals o de salut.
- **Fa servir més ús que una pregunta normal:** són onze respostes en lloc d'una.

## D'on ve

El mètode és el [LLM Council](https://github.com/karpathy/llm-council) d'Andrej Karpathy. La idea de fer-ne una skill amb cinc maneres de pensar ve de la [skill llm-council](https://github.com/aiwithremy/claude-skills-llm-council) d'Ole Lehmann. Aquesta és la nostra versió en català, escrita de nou per a petits negocis.
