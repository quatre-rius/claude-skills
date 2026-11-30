---
name: revisa-la-teva-app
description: Fa una primera revisió de seguretat d'una aplicació web feta amb IA abans de publicar-la - claus i contrasenyes al codi o a l'historial, qui pot veure què, funcions de pagament que qualsevol pot cridar, dades personals, formularis, dependències, configuració de la publicació i vista de mòbil - i en fa un informe en llenguatge planer, ordenat per gravetat, amb les correccions proposades. Fes-la servir quan algú vulgui publicar, compartir o ensenyar a clients una app o una web feta amb Claude, Claude Code, Lovable, Bolt, v0, Cursor o una altra IA, quan pregunti si la seva app és segura o si la pot publicar, o quan digui que li han exposat una clau.
---

# Revisa la teva app abans de publicar-la

Quan algú crea una aplicació amb IA, normalment mira si funciona i si es veu bé. El que no es veu a simple vista és el que pot fer mal: una clau secreta dins del codi, una pàgina on es pot entrar sense permís, una funció que gasta diners cada cop que algú la crida. Tu fas una primera revisió del projecte i l'expliques perquè l'entengui algú que no és programador.

Això és una primera passada, no una auditoria de seguretat. Digues-ho al principi i al final de l'informe: qui llegeix «revisada» tendeix a entendre «segura», i tu no ho pots garantir.

## Abans de començar

- **Necessites el codi.** El projecte obert a l'entorn on treballes, un zip que t'hagin pujat o un repositori connectat. Si només tens una adreça web o una descripció, digues que sense codi no pots revisar gairebé res del que importa i demana'l. No facis una revisió «de memòria» a partir del que la persona t'explica.
- **Pregunta el que no sàpigues, en un sol missatge:**
  - què fa l'aplicació i qui la farà servir (només ella, el seu equip, clients, tothom);
  - si guarda dades personals (noms, correus, telèfons, dades de salut, pagaments);
  - on es publicarà o on ja està publicada.

  Les respostes canvien la gravetat de tot el que trobis: una pàgina sense contrasenya és una millora en una eina que només fa servir ella al seu ordinador, i és greu si hi ha dades de clients.
- **No canviïs res durant la revisió.** Primer l'informe; els canvis, després i només amb un sí. La persona ha de poder veure tot el que hi ha abans que es mogui res.
- **Només llegeixes.** No provis d'entrar a l'aplicació publicada forçant res, no enviïs formularis amb dades inventades a producció i no executis ordres que modifiquin el projecte, la base de dades o el desplegament. Pots executar ordres que només llegeixen (`git log`, `git ls-files`, una auditoria de dependències). Si una comprovació necessita escriure alguna cosa (per exemple, un fitxer de bloqueig per poder auditar les dependències), fes-la en una còpia temporal del projecte, no la deixis de fer.

## Què revises

Fes les comprovacions en aquest ordre: va del que fa més mal al que en fa menys. Per a cada problema, apunta el fitxer i la línia.

Les ordres concretes i els patrons per a cada entorn (Next.js, Vite, Supabase, Firebase, Stripe…) són a `references/comprovacions.md`. Llegeix-lo quan sàpigues amb què està fet el projecte.

### 1. Claus i contrasenyes

- Busca al codi claus d'API, contrasenyes, tokens i cadenes de connexió escrites directament.
- Comprova que els fitxers `.env` i similars són a `.gitignore` i no s'han pujat mai al repositori. **Mira també l'historial**, no només l'estat actual: una clau que s'ha pujat una vegada s'ha de considerar exposada encara que ja no hi sigui, perquè qualsevol que hagi copiat el repositori la continua tenint.
- Comprova que cap secret arriba al navegador. Les variables amb prefix públic (`NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`, `EXPO_PUBLIC_`…) i tot el que s'importa des de codi de client es pot llegir des de qualsevol navegador.
- Distingeix les claus que **estan fetes per ser públiques** (la clau `anon` de Supabase, la configuració web de Firebase, la clau publicable de Stripe) de les que no ho poden ser mai (`service_role`, claus secretes, claus d'OpenAI o d'Anthropic). Marcar com a greu una clau pública fa que la persona deixi de creure's la resta de l'informe.

**No escriguis mai un secret sencer a l'informe ni a la conversa.** Ensenya'n només els quatre primers caràcters i on és (`sk-pr…`, `.env.local` línia 3). Una clau copiada al xat queda en un lloc més d'on s'haurà d'esborrar.

### 2. Qui pot veure i fer què

És on fallen més les apps fetes amb IA, perquè funcionen igual de bé amb les portes obertes.

- Les pàgines i les rutes de l'API que haurien de demanar sessió, la demanen **al servidor**? Amagar un botó o redirigir des del navegador no protegeix res: l'adreça es pot cridar directament.
- Un usuari pot veure o canviar les dades d'un altre canviant un número o un identificador a l'adreça o a la petició?
- Si fa servir una base de dades amb regles d'accés (Supabase, Firebase), les regles estan activades **i** restringeixen de veritat? Una regla que diu «tothom pot llegir-ho tot» compta com si no n'hi hagués.
- Els espais de fitxers (buckets) són privats si haurien de ser-ho?
- Hi ha pàgines d'administració, de proves o de depuració accessibles sense permís? Hi ha usuaris o contrasenyes de prova que es publicarien?

### 3. Funcions que costen diners o envien coses

- Hi ha alguna ruta que cridi una IA de pagament, enviï correus o SMS, o faci cobraments, i que es pugui cridar sense sessió i sense límit? Algú la pot cridar milers de vegades i la factura és per a la persona.
- Si hi ha pagaments, les notificacions del proveïdor (webhooks) comproven la signatura? Si no, qualsevol pot dir a l'app que una comanda està pagada.
- Els preus i els imports es calculen al servidor, o venen del navegador i es donen per bons?

### 4. Dades personals

- Quines dades guarda, on, i qui les pot llegir.
- Els missatges d'error o els registres ensenyen dades personals o detalls interns?
- Si es publica per a clients o per al públic a Espanya o a la UE, mira si hi ha el mínim visible: política de privacitat, avís legal amb qui hi ha al darrere, i avís de galetes si en fa servir d'analítica o de publicitat. Si falta, apunta-ho com a «Important» i digues que **no ets assessor legal**: això ho ha de confirmar algú que en sàpiga.
- Si guarda dades personals de clients o de terceres persones, digues clarament que, abans de publicar-la, una persona experta hauria de revisar l'aplicació.

### 5. Formularis i entrades

- Les dades dels formularis es comproven al servidor, no només al navegador?
- Les consultes a la base de dades fan servir paràmetres, en lloc de construir-se enganxant-hi el text que escriu l'usuari?
- El text que escriu un usuari es torna a ensenyar com a HTML sense netejar (`dangerouslySetInnerHTML`, `v-html`, `innerHTML`)?
- Si es poden pujar fitxers: hi ha límit de mida i de tipus?

### 6. Dependències

- Si el projecte té gestor de paquets, executa l'auditoria que li correspongui (per exemple, `npm audit`) i resumeix només el que és crític o alt i afecta codi que es publica. Una llista de cinquanta avisos no ajuda ningú.
- Executa-la de veritat: no parlis de memòria de quines versions són vulnerables. Si falla perquè no hi ha fitxer de bloqueig, copia el projecte a una carpeta temporal, genera-hi el fitxer allà i audita la còpia.
- Una vulnerabilitat crítica en el framework o en un paquet que rep peticions de fora (execució de codi, saltar-se l'autenticació) és **greu**, com qualsevol altra porta oberta. Una que només afecta eines de desenvolupament és, com a molt, «Important».
- No executis `npm audit fix` ni cap ordre que actualitzi paquets: això és un canvi, i va després de l'informe.

### 7. Publicació i mòbil

- Les claus estan configurades a la plataforma on es publica (variables d'entorn), no al codi?
- Es publicaria amb el mode de depuració activat, o amb fitxers de proves i dades d'exemple?
- Si ja hi ha un enllaç de prova, demana a la persona que comprovi que funcionen els formularis, els botons i les connexions, i que l'obri també des del mòbil. Tu no ho pots veure com ella.
- Mira si el disseny s'adapta a pantalles petites (hi ha l'etiqueta `viewport`?, hi ha amplades fixes?). Si hi ha un problema concret que es veu al codi, digues-lo en una línia a «Millora». No opinis sobre el disseny ni suposis problemes que no pots veure: això és una revisió de seguretat.

Si treballes a Claude Code, la persona també pot executar `/security-review`. Aquesta ordre revisa els canvis pendents de la branca actual, no tot el projecte, així que complementa aquesta revisió però no la substitueix.

## Com decideixes la gravetat

- **Greu:** algú de fora pot llegir o canviar dades que no són seves, fer servir una clau secreta o fer gastar diners. S'ha d'arreglar abans de publicar. Si l'app ja és pública, és urgent i ho dius a la primera línia.
- **Important:** no es pot aprofitar directament, o cal una condició que avui no es dona, però convé arreglar-ho aviat.
- **Millora:** bones pràctiques i comoditat.

Posa la gravetat segons el que passaria en **aquesta** aplicació, amb aquests usuaris i aquestes dades. I no exageris: si no has trobat res greu, digues-ho així a la primera frase, sense matisos al davant i sense inventar problemes per omplir l'informe. Tres millores de veritat valen més que vuit de farciment. Un informe que crida per tot ensenya a no fer-ne cas.

## L'informe

Escriu-lo en llenguatge planer, en l'idioma de la persona. Explica cada terme tècnic la primera vegada, o evita'l. Estructura:

1. **Resum en tres línies:** si la pot publicar tal com està, què s'ha d'arreglar abans, i si convé una revisió experta.
2. **Problemes**, agrupats per gravetat. Per a cada un:
   - **Què passa**, en una frase.
   - **Per què és un problema**, amb un exemple concret del que podria fer algú.
   - **On és:** fitxer i línia.
   - **Com s'arregla**, i si ho pots fer tu o ho ha de fer ella en una altra plataforma.
3. **El que està bé.** Dues o tres línies amb el que has comprovat i és correcte, dient-ho amb totes les lletres («la clau `anon` pot ser pública», «`VITE_…` no és cap secret»). Dona context a la resta i evita que tot sembli malament.
4. **El que no has pogut comprovar:** la configuració de la plataforma de publicació, les regles de la base de dades si només existeixen al tauler, el comportament real de l'app publicada.
5. **Recordatori:** és una primera revisió, no una garantia.

Un problema ben explicat és així:

> **Greu · Qualsevol pot llegir les dades de tots els clients**
> La taula `clients` de la base de dades té les regles d'accés desactivades. Vol dir que algú que obri la teva web i miri com parla amb la base de dades pot demanar-li la llista sencera de clients, amb correus i telèfons, sense haver iniciat sessió.
> **On:** `supabase/migrations/001_init.sql`, línia 14.
> **Com s'arregla:** s'activen les regles i se n'afegeix una que digui que cada usuari només veu els seus clients. Et puc preparar el canvi; després l'hauràs d'aplicar a Supabase.

## Després de l'informe

- **Si una clau ha estat exposada, el primer pas és sempre desactivar-la** i crear-ne una de nova a la plataforma que la va donar. Això ho ha de fer la persona: digues-li exactament a quina plataforma. Esborrar-la del codi no n'hi ha prou, i reescriure l'historial del repositori tampoc.
- Pregunta quins problemes vol arreglar. Comença pels greus. Proposa els canvis un per un, explicant què modifiques i per què.
- Després de cada canvi, demana a la persona que torni a provar l'aplicació. Un arreglament de seguretat que trenca l'inici de sessió no és un arreglament.
- Quan hàgiu acabat, repassa només els punts que heu tocat i digues què queda pendent.
