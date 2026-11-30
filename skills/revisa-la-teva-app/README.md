# revisa-la-teva-app

Una primera revisió de seguretat de la teva aplicació feta amb IA abans de publicar-la.

## Què fa

Revisa el codi del teu projecte i et diu, en paraules que s'entenen:

- si hi ha **claus o contrasenyes** dins del codi, a l'historial del repositori o que es vegin des del navegador;
- si hi ha **pàgines o dades accessibles sense permís**;
- si hi ha **funcions que costen diners** (una IA de pagament, enviar correus, cobrar) que qualsevol pugui cridar sense límit;
- quines **dades personals** guarda i qui les pot veure, i si hi falta el mínim legal visible (política de privacitat, avís legal, galetes);
- si els **formularis** es comproven bé;
- si alguna **llibreria** que fa servir té problemes coneguts;
- si la **publicació** està ben configurada i si l'app funciona bé al **mòbil**.

Reps un informe ordenat per gravetat, amb on és cada problema i com arreglar-lo, i també el que ha trobat bé i el que no ha pogut comprovar. No canvia res del codi fins que tu li dius que sí, i no escriu mai una clau sencera a la conversa.

## Com va

1. Obres el teu projecte amb una IA que pugui llegir el codi (per exemple, Claude Code).
2. Li demanes que revisi l'app. Et pregunta què fa, qui la farà servir i si guarda dades personals.
3. Revisa el projecte i et lliura l'informe.
4. Tries què vols arreglar. Te'n proposa els canvis un per un, i tu tornes a provar l'app després de cada canvi.

Pots dir, per exemple:

> Vull publicar aquesta app. Revisa-la abans.

## Què necessites

- Una IA que pugui llegir els fitxers del teu projecte. Claude Code és el cas més habitual.
- El codi del projecte al teu ordinador o a l'entorn de la IA.

## Què s'instal·la

Res. És només un fitxer d'instruccions. Pot ser que la IA executi les eines que el teu projecte ja té, com ara `npm audit`.

## Privacitat

El codi el veu la IA que facis servir, amb les condicions d'aquella IA. La skill no l'envia enlloc més.

## El que no fa

- **No és una auditoria de seguretat.** És una primera passada que troba els errors més habituals. No pot garantir que la teva app sigui segura.
- **No veu la configuració de la plataforma** on publiques si la IA no hi té accés. Tampoc les regles de la base de dades, si només són al tauler de Supabase o Firebase i no al codi.
- **No prova d'entrar a la teva app publicada.** Només llegeix el codi.
- **No és assessorament legal.** Et diu si hi falta la política de privacitat o l'avís de galetes, però no si el que hi tens és correcte.
- **Si la teva app guarda dades personals de clients o de terceres persones**, fes-la revisar per una persona experta abans de publicar-la.
