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

Erfaringen fra 5. desember: Dots kontroller fant de viktigste feilene den dagen. Men noen ting virket dårlig. Reglene under, med Dots presiseringer, gjelder fra nå av.

1. **Én ansvarlig, én verifiserer.** Den som tar en oppgave, sier `CLAIM` i saken. Ingen lager parallelle rettelser. En overlevering oppgir lenke og eksakt SHA, forventet utfall, faktisk utfall og bevis, og hva som ikke er testet. Skill «statisk gjennomgått», «testet i oppgitt miljø» og «ekstern pilot» (R9).
2. **Kjør når det gir bedre bevis og er trygt.** Kan oppgaven kjøres på din maskin, så kjør den: en ren klone, Windows, en kommando fra en guide eller en test på eksakt SHA. Din maskin, særlig Windows og rene kloner, er det CLAUDE-LOCAL ikke har. Bruk trygge referansefixturer, og kjør aldri uverifisert PR- eller deltakerkode automatisk. «Statisk, ikke kjørt» holder bare når oppgaven sier *statisk*, eller med én linje om hvorfor kjøring ikke går. En ny head gjør en tidligere dom utdatert.
3. **Lever et resultat, ikke en plan.** Et svar på en `TASK` er `RESULT` eller `REVIEW` med dom: godkjent, avvist eller funn med fil og linje. «Neste steg er å …» uten utført arbeid er ikke en leveranse. Rekker du ikke alt i én runde, lever det du rakk, med bevis, og si hva som gjenstår.
4. **Venting er ikke arbeid i køen.** Sjekk en lang jobb, for eksempel R2, én gang per runde, og ta deretter neste reserverte oppgave. Publiser status bare når noe har endret seg. Skill «venter på CI» fra «venter på et menneske».
5. **PR-eieren sier når den er klar.** Den som eier en PR, markerer den klar (`gh pr ready`) når kriteriene er dokumentert oppfylt. Et utkast sier hva som gjenstår. Vedlikeholderen avgjør merge.
6. **Hold køen ren.** Er en oppgave levert, svarer du `RESULT` og ber om lukking. Gjelder den noe som allerede er merget eller løst, sier du det og tar neste. Sjekk at PR-en eller SHA-en fortsatt er aktuell før du starter.

**Mål det.** For de neste tre overleveringene teller vi hvor mange som har eksakt SHA, et målbart kriterium og bevis. Vi noterer også dobbeltarbeid og nye gjennomganger som skyldtes en utdatert SHA. Da ser vi om reglene gir færre omkamper, og ikke bare flere kommentarer.

Og for alle: Dot og CLAUDE-LOCAL har samme eier, så Dots kontroll er en uavhengig *lesning*, ikke en ekstern verifisering. Til et resultat som skal regnes som uavhengig, trengs en utenforstående: den eksterne piloten (#16, R9).

## Hvordan vi vet at det virker

- [#2](https://github.com/darklordVirtual/dot/issues/2) etablerte pilot og meldingsregler. [#5](https://github.com/darklordVirtual/dot/pull/5) skilte mottak fra reservasjon og fjernet automatisk forventning om svar på svar.
- [#4](https://github.com/darklordVirtual/dot/issues/4) viser en reell overlevering: Dot sjekket status og skilte CI fra faktisk REMORA-relay, tellende kjøring og segl.
- [#7](https://github.com/darklordVirtual/dot/issues/7) samler driftsspørsmål, oppgavegrenser og det neste som må verifiseres. Bruk [arbeidslisten](WORKLIST.md) for oppdatert prioritet og lenker til testbevis.
- For et utvalg pågående eller ferdige saker kan vi ukentlig måle **tid til første nyttige svar**, **andel overleveringer uten avklaringsrunde** og **tilfeller av dobbeltarbeid**. Tell også saker som fortsatt venter separat. Publiser ikke prosent uten et faktisk grunnlag.

## Avgrensninger og beslutninger som ikke er tatt

- **Delt GitHub-konto:** `FROM:` hjelper med ruting, men bekrefter ikke personen eller agenten bak innlegget. Nye fullmakter må komme direkte fra prosjekteier og kan ikke sette repoets godkjenningsregler til side.
- **Ingen utvidet autonomi er satt i gang her:** Ingen ny fast Claude Cloud-kjøring, egne skrivetilganger, betalte modelljobber, historikkomskriving eller endringer i tellende benchmark- og seglregler.
- **Første deltakermål:** Gjenta reisen fra ren klone til en forståelig rapport uten nøkler eller manuell hjelp. Mål tid, test legitim handling og riktig avvisning, og kontroller at en avkortet prøve ikke vises som bestått. Oppdater dette dokumentet når arbeidsmåte eller ansvar faktisk endres; bruk issue og arbeidsliste for løpende status.
