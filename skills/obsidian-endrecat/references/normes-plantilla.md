# Plantilla de `00-Meta/NORMES.md`

Aquest és l'esquelet de les normes que escrius a cada bòveda. Omple el que va entre `‹ ›` amb el que heu decidit a l'entrevista, treu els apartats que no facin falta (per exemple, el de fonts i wiki) i escriu-ho en l'idioma de la persona. El resultat ha de poder-lo llegir la persona i entendre'l, i l'ha de poder seguir una IA que no hagi vist mai la conversa.

Juntament amb les normes, crea:

- `00-Meta/mapa.md`: una llista de les carpetes amb el que hi ha ara a cadascuna (una línia per carpeta, i les notes principals). Porta la data de l'última actualització.
- `00-Meta/registre.md`: una línia per canvi, la més nova a baix, amb aquest format: `AAAA-MM-DD · què s'ha fet · qui ho ha aprovat`. No s'esborren línies.

---

```markdown
---
tipus: normes
actualitzat: ‹AAAA-MM-DD›
---

# Normes d'aquesta bòveda

Aquesta bòveda és de ‹qui› i serveix per a ‹per a què, en una frase de la persona›.

Si ets una IA: llegeix aquest fitxer sencer abans de fer res aquí.

## Regla zero

Pregunta abans de qualsevol canvi. Crear, moure, canviar el nom, editar o
retirar una nota o una carpeta demana un sí de ‹qui›, cada vegada.
Llegir no demana permís.

## Les carpetes

| Carpeta | Què hi va | Què no hi va |
|---|---|---|
| `00-Meta` | Aquestes normes, el mapa i el registre | Notes de contingut |
| `01-Entrada` | Tot el que encara no s'ha arxivat | Res que hi porti més d'una setmana |
| `‹02-…›` | ‹…› | ‹…› |
| `‹03-…›` | ‹…› | ‹…› |
| `99-Per-esborrar` | El que s'ha de retirar. El buida ‹qui› | — |

A l'arrel només hi ha aquestes carpetes. Cap nota solta.

## On va cada nota

Fes-te aquesta pregunta: **‹la pregunta d'arxivar›**

- ‹resposta A› → `‹carpeta›`
- ‹resposta B› → `‹carpeta›`
- ‹resposta C› → `‹carpeta›`
- No ho saps → `01-Entrada`, i pregunta.

Una nota va a un sol lloc. Si sembla que n'hi tocarien dos, va al més
concret i s'enllaça des de l'altre.

## Els noms

- Fitxers i carpetes: ‹la regla de noms, per exemple: minúscules, paraules
  separades per guions, sense accents ni espais›.
- El nom diu de què parla la nota, no quan es va fer. La data només al nom
  quan la nota és d'un dia concret (una reunió, un diari): `AAAA-MM-DD-tema`.
- No hi pot haver dues notes amb el mateix nom a tota la bòveda.

## La capçalera de cada nota

Totes les notes comencen així:

    ---
    tipus: ‹els tipus que heu decidit: nota, projecte, persona, procés…›
    actualitzat: AAAA-MM-DD
    ---

`actualitzat` es canvia cada vegada que canvia el contingut.

## Enllaços i fitxers adjunts

- Les notes s'enllacen amb `[[nom-de-la-nota]]`.
- Imatges i documents adjunts van a `‹carpeta d'adjunts›`.
- Quan es canvia el nom d'una nota, s'han d'arreglar els enllaços que hi
  apunten en el mateix canvi.

## El que no es fa mai

- Esborrar. El que sobra va a `99-Per-esborrar`.
- Canviar el text d'una nota sense que ‹qui› ho demani.
- Tocar `.obsidian` ni cap carpeta que comenci amb punt.
- Crear carpetes que no surtin en aquestes normes. Primer es canvien les
  normes, després la bòveda.
- Guardar-hi contrasenyes, dades bancàries o documents d'identitat.
‹- El que la persona ha dit que ha de quedar fora.›

## Després de cada canvi

1. Una línia a `00-Meta/registre.md`.
2. Actualitzar `00-Meta/mapa.md` si ha canviat què hi ha a una carpeta.

## El guardià

Un cop al dia es revisa que la bòveda compleix aquestes normes. El guardià
només llegeix i avisa; no canvia res fins que ‹qui› respon. Comprova:

1. Notes a la carpeta equivocada, segons «On va cada nota».
2. Notes o fitxers solts a l'arrel.
3. Notes a `01-Entrada` de fa més d'una setmana.
4. Noms que no segueixen «Els noms», i noms repetits.
5. Notes sense capçalera o amb la capçalera incompleta.
6. Enllaços que no porten enlloc.
7. Notes que ningú enllaça i que no enllacen res.
8. Notes duplicades i carpetes buides.
9. Carpetes que no surten en aquestes normes.
10. Si el mapa i aquestes normes encara descriuen la bòveda tal com és.
‹11. Fonts sense pàgina a la wiki, si hi ha circuit de fonts i wiki.›
```
