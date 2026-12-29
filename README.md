# Skills de Quatre Rius

Skills que hem creat per a la nostra feina a [Quatre Rius](https://quatrerius.cat) i que ara compartim gratis. Cadascuna és el procés que fem servir nosaltres, no una demo.

## Què és una skill?

Una skill és una carpeta amb un fitxer `SKILL.md`: instruccions escrites que ensenyen a una IA a fer bé una feina concreta. Algunes skills també porten programes que la IA executa. Instal·les la carpeta un cop i, a partir d'aleshores, demanes la feina amb paraules normals.

Les skills fan servir el format obert `SKILL.md`. Les nostres estan escrites per a Claude i provades amb Claude. Altres IA que llegeixen fitxers `SKILL.md` potser funcionen, però no les hem provat.

## Les skills

| Skill | Què fa | Què necessita |
|---|---|---|
| [talking-head-reels](skills/talking-head-reels) | Edita una gravació en brut d'algú parlant a càmera i en fa un reel vertical acabat | Una IA que pugui executar codi, Linux o macOS, uns 2 GB de disc |
| [catala-natural](skills/catala-natural) | Escriu i revisa textos en català perquè sonin naturals i com tu | Qualsevol IA |
| [reunio-a-tasques](skills/reunio-a-tasques) | Converteix una reunió en decisions, tasques amb responsable i termini, i un correu de resum | Qualsevol IA |
| [revisa-la-teva-app](skills/revisa-la-teva-app) | Primera revisió de seguretat d'una app feta amb IA abans de publicar-la | Una IA que pugui llegir el codi del projecte |
| [cap-de-gabinet](skills/cap-de-gabinet) | Ordena les tasques, fa un pla realista del dia o la setmana i prepara reunions | Qualsevol IA |
| [consell](skills/consell) | Passa una decisió difícil per cinc assessors i et torna un veredicte i un primer pas | Qualsevol IA; millor si pot llançar agents |
| [obsidian-endrecat](skills/obsidian-endrecat) | Munta la teva bòveda d'Obsidian a partir d'una entrevista i la manté endreçada amb un guardià diari | L'aplicació d'escriptori de Claude i Obsidian |
| [a-qui-visito](skills/a-qui-visito) | Et diu quins negocis de la zona visitar, amb un motiu comprovat, i què dir-los | Una IA que pugui cercar a internet |

N'anirem afegint a mesura que polim les que fem servir.

## Com està organitzada cada skill

Cada skill és una carpeta dins de `skills/`, i totes segueixen la mateixa estructura:

```text
skills/
└── nom-de-la-skill/
    ├── SKILL.md      instruccions per a la IA (obligatori)
    ├── README.md     explicació per a persones (obligatori)
    ├── references/   material de consulta que la IA llegeix quan li cal (només si n'hi ha)
    ├── kit/          programes que la IA executa (només si en calen)
    └── examples/     feines d'exemple completes (només si ajuden)
```

- **`SKILL.md`** és el que llegeix la IA. Comença amb el nom i una descripció curta, que és el que fa que la IA sàpiga quan fer servir la skill, i continua amb el procés pas a pas.
- **`README.md`** és per a tu. Sempre respon les mateixes preguntes, en aquest ordre:
  1. Què fa, i què reps al final.
  2. Com va: els passos, i què et preguntarà la IA.
  3. Què necessites.
  4. Què s'instal·la al teu ordinador, i d'on ve.
  5. Privacitat: què surt del teu ordinador i què no.
  6. El que no fa, i el que no hem provat.
- **`references/`** té llistes llargues i casos concrets que la IA només llegeix quan la feina ho demana, perquè `SKILL.md` es mantingui curt.
- **`kit/`** hi és només quan la feina necessita programes. Si n'hi ha, la IA els instal·la i els executa tota sola: tu no has de tocar res.
- **`examples/`** té feines reals nostres, perquè la IA (i tu) vegeu com queda una feina completa.

### Les nostres regles

- **Tot en català.** Les instruccions, les explicacions i els exemples. Els programes poden tenir missatges tècnics en anglès.
- **Només publiquem el que fem servir.** Cada skill ha passat per la nostra feina real abans d'arribar aquí.
- **Diem el que no hem provat.** Cada README té un apartat amb els límits, sense amagar-los.
- **Res de privat.** Cap nom de client, cap dada interna, cap clau.
- **La IA ho fa tot.** Si una skill necessita eines, s'instal·len soles. Si no pot, et diu exactament quina ordre falta.
- **Una skill, una feina.** Preferim una skill que faci bé una cosa que una que en faci cinc a mitges.

## Com s'instal·la una skill

Els passos són els mateixos per a totes. Canvia `nom-de-la-skill` pel nom de la carpeta.

**Claude Code**

```bash
git clone https://github.com/quatre-rius/claude-skills.git
mkdir -p ~/.claude/skills
cp -r claude-skills/skills/nom-de-la-skill ~/.claude/skills/
```

Així la tens disponible a tots els teus projectes. Per fer-la servir només en un projecte, copia la carpeta a `.claude/skills/` dins d'aquell projecte.

**Aplicació de Claude**

GitHub no deixa descarregar una sola carpeta, així que: a la pàgina del repositori, clica **Code** i després **Download ZIP**; descomprimeix-lo; entra a `skills/` i comprimeix en un zip només la carpeta de la skill que vulguis. Afegeix aquest zip com a skill personalitzada a la configuració de Claude. Si la skill porta programes (una carpeta `kit/`), cal tenir activada l'execució de codi.

**Altres IA**

Dona la carpeta a la IA i demana-li que llegeixi primer `SKILL.md`.

Després, demana la feina amb les teves paraules. El README de cada skill té un exemple del que pots dir.

## Problemes i idees

Obre una incidència en aquest repositori. Digues quina skill, quina IA i quin sistema operatiu, i enganxa-hi l'error. Ho llegim tot, però som dues persones i no podem prometre un arreglament ràpid.

## Qui som

Quatre Rius és un estudi petit de Girona que fa webs i eines d'IA per a petits negocis. Expliquem el que aprenem, en català, a Instagram i TikTok.

## Llicència

MIT. Vegeu [LICENSE](LICENSE). Pots fer servir, canviar i compartir aquestes skills, també en feina de pagament. Els models i les tipografies que descarreguen algunes skills tenen les seves pròpies llicències.
