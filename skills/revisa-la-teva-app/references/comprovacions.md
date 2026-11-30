# Comprovacions concretes

Ordres i patrons per a les comprovacions de `SKILL.md`. Totes les ordres d'aquest fitxer només llegeixen. Fes servir les que corresponguin al projecte; no cal executar-les totes.

Si no tens terminal (per exemple, t'han pujat un zip a una conversa), fes les mateixes cerques llegint els fitxers, i apunta a «El que no has pogut comprovar» tot el que depenia de `git` o d'una auditoria.

## Índex

1. Saber amb què està fet
2. Secrets al codi
3. Secrets a l'historial de git
4. Secrets que arriben al navegador
5. Claus públiques i claus secretes
6. Rutes i sessió
7. Supabase
8. Firebase
9. Funcions que costen diners
10. Pagaments
11. Entrades i HTML
12. Dependències
13. Publicació

## 1. Saber amb què està fet

Mira `package.json` (dependències i scripts), i si hi ha `next.config.*`, `vite.config.*`, `astro.config.*`, `supabase/`, `firebase.json`, `firestore.rules`, `vercel.json`, `netlify.toml`, `wrangler.toml`, `requirements.txt` o `pyproject.toml`. Amb això ja saps quines seccions d'aquest fitxer et toquen.

## 2. Secrets al codi

```bash
# fitxers d'entorn que git està seguint (no n'hi hauria d'haver cap, tret d'un .env.example sense valors)
git ls-files | grep -iE '(^|/)\.env'

# patrons de claus conegudes
grep -rnIE "sk-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{10,}|rk_live_|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[baprs]-|AIza[0-9A-Za-z_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY" \
  --exclude-dir={node_modules,.git,dist,build,.next,.venv} .

# assignacions sospitoses
grep -rnIiE "(password|passwd|secret|api_?key|_key|token|service_role)['\"]?\s*[:=]\s*['\"][^'\"]{8,}" \
  --exclude-dir={node_modules,.git,dist,build,.next,.venv} .
```

Mira també: cadenes de connexió (`postgres://usuari:contrasenya@…`, `mongodb+srv://…`), fitxers de claus de servei (`*serviceAccount*.json`, `*-firebase-adminsdk-*.json`), i còpies de seguretat o bolcats de dades (`*.sql`, `*.dump`, `*.csv` amb dades reals).

Comprova que `.gitignore` té `.env`, `.env.*` (deixant passar `.env.example`) i les carpetes de sortida.

Quan n'apuntis una, escriu-ne només els quatre primers caràcters.

## 3. Secrets a l'historial de git

```bash
# fitxers d'entorn que s'han pujat alguna vegada
git log --all --diff-filter=A --name-only --pretty=format: | sort -u | grep -iE '(^|/)\.env|serviceAccount|adminsdk|\.pem$'

# commits on ha aparegut o desaparegut un patró de clau
git log --all --oneline -S'sk_live_'
git log --all --oneline -S'service_role'
git log --all --oneline -G'sk-[A-Za-z0-9_-]{20,}'
```

Si en surt alguna, és **greu** encara que el fitxer ja no hi sigui: la clau s'ha de desactivar i tornar a crear. Si el repositori és públic o ho ha estat, digues-ho amb aquestes paraules: s'ha de donar per vista.

Si el projecte no té `.git` (un zip), no pots comprovar l'historial. Pregunta si el codi és en algun repositori i si és públic.

## 4. Secrets que arriben al navegador

- **Next.js:** tot el que comença per `NEXT_PUBLIC_` s'incrusta al codi del navegador. Un fitxer amb `"use client"`, i tot el que importa, també hi va. Busca variables sense prefix públic llegides des de components de client: o bé fallen, o bé algú les ha copiat a mà al codi.
- **Vite (React, Vue, Svelte):** `VITE_`. En una app només de client, sense servidor propi, **no hi ha cap lloc segur per a un secret**: qualsevol clau que faci servir es pot llegir.
- **Astro, SvelteKit:** `PUBLIC_`. **Expo:** `EXPO_PUBLIC_`. **Create React App:** `REACT_APP_`.

```bash
grep -rnIE "(NEXT_PUBLIC_|VITE_|PUBLIC_|EXPO_PUBLIC_|REACT_APP_)[A-Z0-9_]*(SECRET|SERVICE|PRIVATE|PASSWORD|OPENAI|ANTHROPIC|STRIPE_SECRET)" \
  --exclude-dir={node_modules,.git} .
```

Si hi ha una carpeta de sortida ja construïda (`dist/`, `.next/static/`, `build/`), cerca-hi els mateixos patrons de la secció 2: és el que rebrà el navegador de veritat.

El cas més habitual en apps fetes amb IA: es crida l'API d'OpenAI, d'Anthropic o similar directament des del navegador, amb la clau a dins. És greu. La crida ha de passar per una funció de servidor.

## 5. Claus públiques i claus secretes

| Poden ser al navegador | No hi poden ser mai |
|---|---|
| Supabase: adreça del projecte i clau `anon` o `publishable` | Supabase: `service_role` o `secret` |
| Firebase: l'objecte de configuració web (`apiKey`, `projectId`…) | Firebase: fitxer del compte de servei (Admin SDK) |
| Stripe: `pk_live_…`, `pk_test_…` | Stripe: `sk_live_…`, `rk_live_…`, el secret del webhook (`whsec_…`) |
| Identificadors d'analítica, clau de Maps restringida per domini | Claus d'OpenAI, Anthropic, Resend, SendGrid, Twilio, AWS |

Les de l'esquerra són públiques **perquè la protecció és en un altre lloc**: les regles d'accés. Si trobes una clau `anon` al navegador, no la marquis com a problema; ves a comprovar les regles (seccions 7 i 8). Si no les pots veure, això va a «El que no has pogut comprovar», amb el risc explicat.

## 6. Rutes i sessió

Fes la llista de totes les rutes de servidor i, per a cadascuna, respon: comprova qui la crida? comprova que les dades que toca són d'aquella persona?

- **Next.js:** `app/**/route.ts`, `pages/api/**`, i les funcions amb `"use server"`. Un `middleware.ts` que redirigeix a l'inici de sessió protegeix les pàgines que cobreix el seu `matcher`, però cada ruta d'API i cada acció de servidor ha de comprovar la sessió ella mateixa.
- **Express, Fastify, Hono, Flask, FastAPI:** mira quines rutes queden fora del middleware d'autenticació.
- **Funcions:** `supabase/functions/`, `netlify/functions/`, `functions/` de Firebase o Cloudflare.

Senyals d'alerta:

- Una ruta que rep un identificador (`/api/factures/123`, `?userId=`) i el fa servir per consultar sense comparar-lo amb l'usuari de la sessió.
- L'identificador de l'usuari o el rol arriben al cos de la petició en lloc de sortir de la sessió.
- La comprovació «és administrador?» es fa només al navegador.
- Rutes com `/admin`, `/debug`, `/test`, `/seed`, `/api/reset`.
- CORS amb `*` en una API que fa servir galetes o credencials.

## 7. Supabase

- A `supabase/migrations/*.sql`, cada taula amb dades ha de tenir `alter table … enable row level security;`. Una taula creada per SQL sense aquesta línia és oberta a qualsevol que tingui la clau `anon`, que és pública.
- Activar-les no n'hi ha prou: mira les polítiques. `using (true)` o `with check (true)` per al rol `anon` o `authenticated` vol dir «tothom». Una bona política compara amb l'usuari: `using (auth.uid() = user_id)`.
- Les polítiques d'escriptura (`insert`, `update`, `delete`) importen tant com les de lectura.
- `service_role` només en codi de servidor. Si surt en un fitxer de client o en una variable amb prefix públic, és greu: aquesta clau se salta totes les regles.
- Buckets: mira si es creen amb `public: true` i què s'hi desa.
- Funcions SQL amb `security definer`: s'executen amb tots els permisos; mira què deixen fer.

Si no hi ha carpeta `supabase/` al projecte, les taules s'han creat des del tauler i **no pots veure'n les regles**. Digues-ho, i demana a la persona que obri el tauler de Supabase i miri si hi ha avisos de seguretat a les taules (el tauler els marca) o que t'enganxi les polítiques.

## 8. Firebase

- `firestore.rules`, `storage.rules`, `database.rules.json`. Greu: `allow read, write: if true;`, o una regla amb data (`request.time < timestamp.date(…)`), que és el mode de prova i caduca o, pitjor, encara és oberta.
- `allow read, write: if request.auth != null;` vol dir «qualsevol persona registrada ho pot llegir i canviar tot». Si el registre és obert, és gairebé el mateix que públic.
- Les regles bones comparen `request.auth.uid` amb el propietari del document.
- Si no hi ha fitxers de regles al projecte, són només a la consola: no les pots veure. Demana-les.

## 9. Funcions que costen diners

Busca les crides a serveis de pagament per ús i mira des d'on es poden disparar:

```bash
grep -rnIE "openai|anthropic|generativelanguage|replicate|elevenlabs|resend|sendgrid|mailgun|twilio|nodemailer" \
  --include=*.{ts,tsx,js,jsx,mjs,py} --exclude-dir={node_modules,.git} .
```

Per a cada ruta que en cridi una: demana sessió? hi ha algun límit per usuari o per adreça IP? hi ha un límit de mida del que s'envia (un text enorme a una IA costa molt)? Si es pot cridar sense sessió i sense límit, és greu quan l'app és pública.

Recomana també, sempre, posar un límit de despesa al tauler del proveïdor: és l'única protecció que funciona encara que el codi falli.

Un formulari de contacte obert que envia correus sense cap protecció (captcha, límit) és «Important»: es pot fer servir per enviar correu brossa en nom seu.

## 10. Pagaments

- **Webhooks de Stripe:** la ruta ha de verificar la signatura (`stripe.webhooks.constructEvent` amb el secret `whsec_…` i el cos sense processar). Sense això, qualsevol pot enviar un «pagament completat» fals.
- L'import i el producte s'han de decidir al servidor a partir d'un identificador, no rebre's del navegador.
- Donar accés a allò que s'ha comprat ha de dependre del webhook verificat, no d'arribar a la pàgina `/gracies`.
- L'app no hauria de tocar ni desar mai números de targeta: això ho fa el proveïdor.

## 11. Entrades i HTML

```bash
grep -rnIE "dangerouslySetInnerHTML|v-html|innerHTML\s*=|\{@html" --exclude-dir={node_modules,.git} .
grep -rnIE "(query|execute|raw)\(\s*[\`'\"].*(\\$\{|\+ )" --include=*.{ts,js,py} --exclude-dir={node_modules,.git} .
```

- HTML sense netejar: només és un problema si el contingut pot venir d'un usuari.
- SQL construït amb text de l'usuari: `` `select … where id = ${id}` `` amb una llibreria que no el parametritza. Les consultes amb el client de Supabase o amb un ORM normalment ja ho fan bé.
- Validació només al navegador (`required`, comprovacions en un component) sense res equivalent a la ruta de servidor.
- Pujada de fitxers: límit de mida, tipus permesos, i que el nom del fitxer no decideixi on es desa.
- Redireccions a una adreça que arriba per paràmetre (`?next=`, `?redirect=`).

## 12. Dependències

| Projecte | Ordre |
|---|---|
| npm | `npm audit --omit=dev` |
| pnpm | `pnpm audit --prod` |
| yarn | `yarn npm audit` (v2+) o `yarn audit` (v1) |
| Python | `pip-audit`, si està instal·lat |

Resumeix només el que és crític o alt. Per a cada cas, digues el paquet, què permet i si s'arregla actualitzant. No instal·lis eines noves ni executis `fix` durant la revisió.

Si falla perquè no hi ha fitxer de bloqueig (`ENOLOCK`), no ho deixis córrer i no en generis cap dins del projecte. Fes-ho en una còpia:

```bash
T=$(mktemp -d) && cp package.json "$T"/ && (cd "$T" && npm install --package-lock-only --ignore-scripts >/dev/null 2>&1 && npm audit --omit=dev)
```

Apunta també com a «Millora» que el projecte no té fitxer de bloqueig: sense ell, cada instal·lació pot portar versions diferents.

Només si no hi ha xarxa o no hi ha gestor de paquets instal·lat, apunta-ho a «El que no has pogut comprovar». No hi posis versions vulnerables de memòria.

## 13. Publicació

- Fitxers de configuració de la plataforma (`vercel.json`, `netlify.toml`, `wrangler.toml`, `Dockerfile`, `fly.toml`): hi ha secrets escrits?
- Mode de depuració: `DEBUG=True` (Django, Flask), `NODE_ENV` que no és `production`, mapes de codi font publicats amb codi de servidor.
- Dades i usuaris de prova: scripts `seed` que creen `admin@…` amb una contrasenya fixa.
- Pàgines que ensenyen l'error sencer a l'usuari (traces, consultes SQL).
- Capçaleres de seguretat i HTTPS: la majoria de plataformes modernes ja posen HTTPS. Si falta alguna capçalera, és «Millora».

El que hi ha configurat al tauler de la plataforma (variables d'entorn, dominis, qui hi té accés) no ho veus des del codi. Demana a la persona que ho comprovi i digues-li què ha de mirar: que les claus secretes hi siguin com a variables d'entorn, i que les de proves i les reals no estiguin barrejades.
