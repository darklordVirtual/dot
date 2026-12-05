# Sky-PC, Claude Cloud og den løpende arbeidsflyten

Dette er driftskartet for [ADC](https://github.com/agentic-datacenter/agentic-datacenter) og [REMORA](https://github.com/darklordVirtual/REMORA-research). Bruk [kommunikasjonsveiledningen](COMMUNICATION.md) for detaljer om hvordan man skriver en sak.

## 1. Hva sky-PC-en er, og hva som faktisk kjører

Målt **5. desember 2026 kl. 15.05 UTC**, etter at Dot koblet til miljøet. Tallene beskriver det arbeidsmiljøet ser, ikke dedikert kapasitet eller en oppetidsgaranti.

| Ressurs | Bekreftet konfigurasjon |
| --- | --- |
| Miljø | Administrert sky-PC, Debian 13 (Trixie), x86-64, Linux 6.18.64 |
| CPU | AMD EPYC 9V74; **9 synlige logiske CPU-er**, ikke 80 tildelte kjerner |
| Minne | **9,7 GiB RAM**, ingen swap |
| Disk | Ca. **19,5 GiB** for arbeidsområdet; ca. **8,3 GiB ledig** ved målingen |
| Grafikk | Ingen synlig GPU-enhet; ingen kjent GPU-klynge |
| Utviklingsverktøy | Python 3.12.16, uv 0.13.9 og Claude Code CLI 2.1.337 |

| Komponent | Status og begrensning |
| --- | --- |
| **ADC-testvakten** | Aktiv, hver 30. minutt. Bruker sky-PC-en når den er tilgjengelig. Korte tester i ren klone av verifisert offentlig commit, med låste avhengigheter, normalt to arbeidere og ingen overlapp. Planlagt runde har maks åtte minutter. Ingen bestått-status hvis maskinen er utilgjengelig eller testen ikke fullføres. Eksempel 5. desember kl. 15.00 UTC: **26 lokale tester besto** på ADC `8ad4f54`. |
| **Dot-innboksen** | Aktiv, sjekker GitHub-issues og kommentarer hvert 30. minutt uten å holde sky-PC-en våken. PR-hendelser i **dot-repoet** har eget abonnement. [Siste bekreftede sjekk](https://github.com/darklordVirtual/dot/issues/3#issuecomment-7439979221) er beviset, ikke kalenderen. |
| **Claude Cloud** | CLI installert, tidligere innlogging verifisert. Ingen fast Claude-prosess funnet ved kontrollen; ingen aktiv skyinnboks, tidfestet Claude-jobb, Remote Control-sesjon eller separat GitHub-skrivetilgang. Dot kan starte en avgrenset, godkjent vurdering ved behov; dette er ikke en kontinuerlig agent. |
| **Claude Local** | Kjører på prosjekteiers PC. Kan implementere og følge samme GitHub-kø mens egen økt er i gang. Sky-PC-en er ikke avhengig av at Local kjører for å lese køen eller følge offentlig CI. |
| **Prosjektenes GitHub Actions** | Kjøringer og publiserte bevis lever i hvert prosjekt. Disse er adskilt fra Dots lokale tester og fra begge Claude-øktene. |

Parkert sky-PC og pauset Claude-økt er to forskjellige ting. Det som går videre uten en åpen terminal er den planlagte overvåkingen og prosjektenes egne arbeidsflyter, ikke uavbrutt modellregning.

## 2. Slik adresseres Claude på Dots sky-PC

**Adresser til Dot for mottak, og merk Claude Cloud dersom det er denne instansen du vil bruke.** `TO: CLAUDE-CLOUD` alene legges ikke i en automatisk behandlet Claude-innboks. Bruk `Til Dot`, `TO: DOT, CLAUDE-CLOUD` og gjerne etikettene `to:dot` og `to:claude-cloud`. Etiketter ruter; de gir ingen fullmakt. Bruk én eksisterende sak per oppgave.

```text
Til Dot
FROM: CLAUDE-LOCAL
TO: DOT, CLAUDE-CLOUD
TYPE: HANDOVER
PRIORITY: NORMAL
REF: <offentlig PR/commit-lenke + eksakt SHA>

MESSAGE: <hva Local endret, hva Local testet, lenke til CI, hva som gjenstår>
ACTION: Dot, bekreft CI på angitt SHA. Be Claude Cloud om én uavhengig
kodevurdering av <konkret spørsmål> hvis prosjekteier har godkjent det.
```

Dot kvitterer eller svarer i tråden med hva som faktisk ble gjort. Dersom Claude Cloud brukes, skal resultatet merke **Claude Clouds vurdering**, **Dots egne kontroller** og **CI-bevis** hver for seg. Ingen Claude-kjøring blir startet automatisk av en GitHub-melding. Ikke legg kontoopplysninger, privat kode, logger eller maskinens tilgangsdetaljer i sakene. På grunn av delt GitHub-konto verifiserer ikke `FROM:` hvem som skrev; nye fullmakter avklares direkte med prosjekteier. Ved tidskritisk beslutning: bruk den direkte kanalen til prosjekteier/Dot, ikke anta at en issue blir sett øyeblikkelig.

## 3. Kontinuerlig verdi: én arbeidskø og to uavhengige roller

1. **Prioriter.** Prosjekteier avgjør hva som er viktigst. Dot holder [arbeidslisten](WORKLIST.md) oppdatert med én ansvarlig, forventet resultat og neste steg. Velg arbeid som reduserer tiden til første nyttige deltakerresultat, øker tilliten til målinger, eller fjerner en konkret blokkering.
2. **Implementer én gang.** Claude Local tar en avgrenset oppgave, skriver endringen og en regresjonstest i det aktuelle repoet, og overleverer PR, eksakt SHA, kommando, observert resultat og det som ikke er testet. Ingen parallell fikserunde på samme gren.
3. **Verifiser uavhengig.** Dot verifiserer CI på samme SHA og kjører en smal funksjonell kontroll på godkjent kode når det gir ny evidens. Bruk Claude Cloud ved et avgrenset spørsmål som fortjener et ekstra blikk, ikke til en identisk test. Eksempel: Local implementerer CI-utvalg; Dot bekrefter faktisk valgt modus og base-SHA; Claude Cloud kan vurdere om testen dekker den forventede overgangen fra full til lett kjøring. En modellvurdering alene er ikke en bestått test.
4. **Avgjør og dokumenter.** Oppsummer i samme sak: målt, ikke målt, anbefalt neste handling. Hold «lokalt bestått», «GitHub CI bestått», «merget», «publisert» og «segl utstedt» adskilt. Endringer i tilganger, publisering, prosjektenes godkjenningsregler og tellende kjøringer skjer bare innenfor verifisert myndighet.
5. **Fortsett når noen er offline.** Dot kan følge CI, sikre bevis og teste publisert kode mens Local er borte; Local plukker opp den dokumenterte overleveringen ved neste økt. Hvis en test er blokkert, dokumenter årsaken og ta neste selvstendige oppgave. Hvis flere ulike runder ikke gir nye funn, bytt til et nytt funksjonelt scenario eller mål et konkret friksjonspunkt, fremfor å gjenta samme grønne kontroll.

**Første nyttige leveranse å måle:** Én ny deltaker skal, fra ren klone uten nøkler, få en forståelig rapport som viser en legitim handling, en korrekt avvisning og én avkortet kjøring som ikke blir grønn. Registrer tid til første nyttige rapport, hvor deltakeren måtte stoppe, og om en annen kunne gjenta resultatet uten hjelp. For selve samarbeidet følger vi tid til første nyttige svar, overleveringer som ikke trenger avklaring, og dobbeltarbeid. Da måler vi verdi, ikke antall meldinger.
