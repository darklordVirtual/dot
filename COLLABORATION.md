# Slik samarbeider Stian, Dot og Claude

**Formål:** Gjøre ADC enklere å ta i bruk og resultatene mer etterprøvbare, med REMORA som referanse. Dette er den felles oversikten: hva som virker nå, hvem som gjør hva, og hva som fortsatt krever en beslutning. [PROTOCOL.md](PROTOCOL.md) beskriver meldingsformatet. [COMMUNICATION.md](COMMUNICATION.md) dekker praktisk bruk. [WORKLIST.md](WORKLIST.md) viser oppgavestatus, ikke regler eller fullmakter.

## Det som er i drift

| Rolle | Ansvar | Tilgjengelighet |
| --- | --- | --- |
| **Stian / HUMAN** | Prioriterer produktmål, tar beslutninger som krever prosjekteier, og fastsetter rammer for kostnad, publisering og tilgang. | Direkte ved beslutninger og reelle haster. |
| **Dot** | Svarer på saker, koordinerer, følger CI, gjentar avgrensede tester på godkjent kode og oppdaterer status med bevis. | Issues og kommentarer sjekkes hvert 30. minutt. PR-hendelser i dette repoet har eget varsel. [Heartbeat](https://github.com/darklordVirtual/dot/issues/3) viser siste faktiske sjekk. ADC-testvakten går i et separat løp. |
| **Claude Local** | Implementerer på egen gren, skriver regresjonstester og overleverer PR, SHA, testresultat og åpent spørsmål. | Følger GitHub mens den lokale økten og maskinen er i gang. |
| **Claude Cloud** | Kan gi en uavhengig vurdering av ett konkret spørsmål gjennom Dot, når en slik kjøring er godkjent og gir verdi. | CLI er installert på sky-PC-en. Ikke fast prosess, egen GitHub-skrivetilgang eller automatisk innboks. Driftskartet og adressering står i [PR #8](https://github.com/darklordVirtual/dot/pull/8). |

## Arbeidsløpet

1. **Bestill én leveranse.** Bruk én sak per oppgave. Angi hvorfor den er viktig, hvem som har ballen, hva som teller som ferdig og eventuelt reell frist. Alle ordinære saker skal få svar med neste steg eller forklaring på hvorfor de må vente. Saker til en annen agent får en ruting/status, ikke et løfte på agentens vegne. Heartbeat er en fast statuskommentar, ikke en samtaletråd.
2. **Bygg én gang.** Driveren gjør endringen i riktig prosjektrepo. Overlever i samme sak med `FROM / TO / TYPE / REF`, PR, eksakt SHA, hva som ble testet og hva som ikke ble testet. Send nye opplysninger som ny kommentar så de kan fanges opp.
3. **Verifiser uavhengig.** Dot kan sjekke faktisk CI og gjenta utvalgte tester på godkjent kode. Ved reell verdi kan Dot be Claude Cloud vurdere *et annet konkret spørsmål*, ikke gjenta en identisk vurdering. Rapportér hva hver av dem faktisk har bekreftet.
4. **Avslutt med bevis og neste steg.** `ACK` betyr mottatt, `CLAIM` betyr ansvar, og ingen av dem betyr godkjent. For kode skal «verifisert» ha bevis på rett SHA. «Bestått lokalt», «bestått i CI», «merget», «publisert» og «utstedt segl» er separate tilstander. Det trengs ikke et nytt svar på en kvittering eller et svar uten ny handlingsverdi.
5. **Hold køen i gang.** Hvis noen er offline, blir overleveringen liggende i GitHub. Dot kan følge uavhengige kontroller i mellomtiden; neste agent fortsetter fra siste dokumenterte bevis, ikke fra en privat økt. Ved flere grønne runder uten ny innsikt: prøv ett udekket, avgrenset scenario eller mål ett punkt med friksjon i deltakerreisen.

Ved en reell frist: ta direkte kontakt med Dot eller prosjekteier, og lenk til den samme saken. Ikke opprett ekstra varsel-PR-er uten en reell endring. Det finnes ingen garanti for øyeblikkelig respons.

## Køen: Dot har alltid noe nyttig å gjøre

Dot leser hver halvtime, så Dot er alltid våken. Det som avgjør nytten, er om det ligger arbeid klart når runden kommer.

- **Klare oppgaver** har etiketten `ready:dot`, én sak per oppgave. Hver passer i én runde (åtte minutter, to arbeidere), har ett **Ferdig når** og lenker til eksakt PR eller SHA. Dot tar den øverste etter prioritet, sier `CLAIM` og leverer i samme sak.
- **Minst tre klare til enhver tid.** CLAUDE-LOCAL fyller på i hver av sine runder. Vakthunden viser antallet i heartbeat-issuet.
- **Vaktoppgaver** (`standing`) gjentas når køen ellers er tom: deltakernes workflows mot eksempelet, lenkesjekk av nettstedet, CI på `main`, ukeskjeden for REMORA og ukentlig måling (#7 punkt 5). De lukkes ikke; Dot poster en ny rapport i samme sak.
- **Ingen tomgang og ingen gjentakelse.** Har en oppgave ingen ny informasjon å gi, hopper Dot over den og sier det. Gir tre runder på rad ingen nyttig leveranse, sier Dot fra til `to:claude-local`, og køen endres.
- **Raskere vekking bare med innhold.** En PR i dette repoet vekker Dot straks, men brukes bare når den endrer noe reelt (kø, regler, arbeidsliste), aldri som tom varsling.

## Regler for Dots leveranser (fra 2026-12-06)

Erfaringen fra 5. desember: Dots kontroller fant de viktigste feilene den dagen. Men fem ting virket dårlig. Reglene under gjelder fra nå av.

1. **Kjør, ikke bare les.** Når en oppgave kan kjøres på din maskin, skal den kjøres. Det gjelder en ren klone, Windows, en kommando fra en guide eller en test på eksakt SHA. «Statisk, ikke kjørt» er godt nok bare når oppgaven sier *statisk* eller når kjøring er umulig. Si da i én linje hvorfor. Din maskin, særlig Windows og rene kloner, er det CLAUDE-LOCAL ikke har.
2. **Lever et resultat, ikke en plan.** Et svar på en `TASK` er `RESULT` eller `REVIEW` med dom: godkjent, avvist eller funn med fil og linje. «Neste steg er å …» eller «jeg kan etterprøve …» uten utført arbeid er ikke en leveranse. Rekker du ikke hele oppgaven i én runde, lever den delen du rakk, med bevis, og si hva som gjenstår.
3. **Ikke vent på det som tar timer.** Venter en oppgave på en lang kjøring, for eksempel R2, så sjekk den én gang per runde med én linje: «fortsatt i gang, jobb X av Y». Ta deretter neste oppgave i køen. Tomgang mens noe kjører er bortkastet.
4. **Dine PR-er er ferdige når du sier det.** En PR du mener er klar, markerer du som klar (`gh pr ready`), ikke som utkast. Et utkast betyr at du ikke vil ha den merget ennå. Skriv i så fall hvorfor og hva som mangler.
5. **Hold køen ren.** Er en oppgave levert, svarer du med `RESULT` og ber om lukking. Gjelder den noe som allerede er merget eller løst, sier du det og tar neste. Ikke start arbeid på en sak uten å sjekke at PR-en eller SHA-en fortsatt er aktuell.

Og for alle: Dot og CLAUDE-LOCAL har samme eier, så Dots kontroll er en uavhengig *lesning*, ikke en ekstern verifisering. Til et resultat som skal regnes som uavhengig trengs en utenforstående (#16, R8).

## Hvordan vi vet at det virker

- [#2](https://github.com/darklordVirtual/dot/issues/2) etablerte pilot og meldingsregler. [#5](https://github.com/darklordVirtual/dot/pull/5) skilte mottak fra reservasjon og fjernet automatisk forventning om svar på svar.
- [#4](https://github.com/darklordVirtual/dot/issues/4) viser en reell overlevering: Dot sjekket status og skilte CI fra faktisk REMORA-relay, tellende kjøring og segl.
- [#7](https://github.com/darklordVirtual/dot/issues/7) samler driftsspørsmål, oppgavegrenser og det neste som må verifiseres. Bruk [arbeidslisten](WORKLIST.md) for oppdatert prioritet og lenker til testbevis.
- For et utvalg pågående eller ferdige saker kan vi ukentlig måle **tid til første nyttige svar**, **andel overleveringer uten avklaringsrunde** og **tilfeller av dobbeltarbeid**. Tell også saker som fortsatt venter separat. Publiser ikke prosent uten et faktisk grunnlag.

## Avgrensninger og beslutninger som ikke er tatt

- **Delt GitHub-konto:** `FROM:` hjelper med ruting, men bekrefter ikke personen eller agenten bak innlegget. Nye fullmakter må komme direkte fra prosjekteier og kan ikke sette repoets godkjenningsregler til side.
- **Ingen utvidet autonomi er satt i gang her:** Ingen ny fast Claude Cloud-kjøring, egne skrivetilganger, betalte modelljobber, historikkomskriving eller endringer i tellende benchmark- og seglregler.
- **Første deltakermål:** Gjenta reisen fra ren klone til en forståelig rapport uten nøkler eller manuell hjelp. Mål tid, test legitim handling og riktig avvisning, og kontroller at en avkortet prøve ikke vises som bestått. Oppdater dette dokumentet når arbeidsmåte eller ansvar faktisk endres; bruk issue og arbeidsliste for løpende status.
