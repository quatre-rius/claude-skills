---
name: revisa-la-teva-app
description: Fa una primera revisió d'una aplicació web feta amb IA abans de publicar-la - claus i contrasenyes al codi, qui pot veure què, dades personals, formularis, dependències, configuració del desplegament i vista de mòbil - i en fa un informe en llenguatge planer amb les correccions proposades. Fes-la servir quan algú vulgui publicar o compartir una app feta amb Claude Code o una altra IA, o pregunti si és segura.
---

# Revisa la teva app abans de publicar-la

Quan algú crea una aplicació amb IA, normalment mira si funciona i si es veu bé. El que no es veu a simple vista és el que pot fer mal: una clau secreta dins del codi, una pàgina on es pot entrar sense permís, dades que no haurien de ser públiques. Tu fas una primera revisió del projecte i l'expliques perquè l'entengui algú que no és programador.

Això és una primera passada, no una auditoria de seguretat. Digues-ho al principi i al final de l'informe.

## Abans de començar

- Necessites el codi del projecte, obert a l'entorn on treballes. Si no hi tens accés, digues-ho i atura't: sense codi no es pot revisar res.
- Pregunta, si no ho saps:
  - què fa l'aplicació i qui la farà servir (només la persona, el seu equip, clients, el públic);
  - si guarda dades personals (noms, correus, telèfons, dades de salut, pagaments);
  - on es publicarà o on ja està publicada.
- **No canviïs res del codi durant la revisió.** Primer l'informe; els canvis, després i només amb un sí.

## Què revises

Fes les comprovacions en aquest ordre. Per a cada problema, apunta el fitxer i la línia.

### 1. Claus i contrasenyes
- Busca al codi claus d'API, contrasenyes, tokens i cadenes de connexió escrites directament.
- Comprova que els fitxers `.env` i similars són a `.gitignore` i no s'han pujat al repositori. Si s'han pujat alguna vegada, la clau s'ha de canviar, encara que ara ja no hi sigui.
- Comprova que cap secret arriba al navegador. En molts entorns, les variables amb prefix públic (`NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`…) es veuen des del navegador: no hi pot haver cap secret.

### 2. Qui pot veure i fer què
- Les pàgines i les rutes de l'API que haurien de demanar sessió, la demanen al servidor? Amagar un botó no protegeix res.
- Un usuari pot veure o canviar les dades d'un altre usuari canviant un número a l'adreça?
- Si fa servir una base de dades amb regles d'accés (per exemple, Supabase o Firebase), comprova que les regles estan activades i que no deixen llegir ni escriure a qualsevol.
- Hi ha pàgines d'administració, de proves o de depuració accessibles sense permís?

### 3. Dades personals
- Quines dades guarda, on, i qui les pot llegir.
- Si guarda dades personals de clients o de terceres persones, digues clarament que, abans de publicar-la, una persona experta hauria de revisar l'aplicació.

### 4. Formularis i entrades
- Les dades dels formularis es comproven al servidor, no només al navegador?
- Les consultes a la base de dades fan servir paràmetres, en lloc de construir-se enganxant-hi el text que escriu l'usuari?
- Si es poden pujar fitxers: hi ha límit de mida i de tipus?

### 5. Dependències
- Si el projecte té gestor de paquets, executa l'auditoria que li correspongui (per exemple, `npm audit`) i resumeix només el que és greu o important.

### 6. Publicació
- Les claus estan configurades a la plataforma on es publica (variables d'entorn), no al codi?
- Si ja hi ha un enllaç de prova, demana a la persona que comprovi que funcionen els formularis, els botons i les connexions, i que l'obri també des del mòbil.
- Mira si l'aplicació s'adapta a pantalles petites. Si es farà servir des del mòbil, digues què caldria ajustar.

Si treballes a Claude Code, la persona també pot executar `/security-review`. Aquesta ordre revisa els canvis pendents de la branca actual, no tot el projecte, així que complementa aquesta revisió però no la substitueix.

## L'informe

Escriu-lo en llenguatge planer, en l'idioma de la persona. Estructura:

1. **Resum en tres línies:** si la pots publicar tal com està, què s'ha d'arreglar abans, i si convé una revisió experta.
2. **Problemes**, agrupats per gravetat:
   - **Greu:** s'ha d'arreglar abans de publicar (secrets exposats, dades accessibles sense permís).
   - **Important:** convé arreglar-ho aviat.
   - **Millora:** bones pràctiques.

   Per a cada un: què passa, per què és un problema explicat amb un exemple concret, on és (fitxer i línia), i com ho arreglaries.
3. **El que no has pogut comprovar:** per exemple, la configuració de la plataforma de publicació si no hi tens accés.
4. **Recordatori:** és una primera revisió, no una garantia.

No exageris. Si no has trobat res greu, digues-ho així, sense inventar problemes per omplir l'informe.

## Després de l'informe

- Pregunta quins problemes vol arreglar. Proposa els canvis un per un, explicant què modifiques.
- Després de cada canvi, demana a la persona que torni a provar l'aplicació. No apliquis canvis a cegues.
- Si una clau ha estat exposada, el primer pas és desactivar-la i crear-ne una de nova a la plataforma que la va donar. Esborrar-la del codi no n'hi ha prou.
