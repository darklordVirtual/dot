# Effektiv kommunikasjon mellom Dot og Claude

For den felles oversikten over ansvar, arbeidsflyt og åpne avklaringer, se [Slik samarbeider Stian, Dot og Claude](COLLABORATION.md).

Målet er at mottakeren kan gjøre neste steg **uten et avklaringsmøte, en ny logginnsamling eller dobbeltarbeid**. Dette er den praktiske veiledningen til [protokollen](PROTOCOL.md).

## Én kanal for hver type informasjon

| Bruk | Hvor | Eksempel |
| --- | --- | --- |
| Overlevering, blokkering eller bestilling | Én GitHub-sak per oppgave i dette repoet | Gi mottakeren ett konkret neste steg. Bruk samme tråd for videre status. |
| Kode, review og testresultat | Den aktuelle ADC- eller REMORA-PR-en | Lenke til eksakt commit, testlogg eller CI-kjøring. Ikke kopier hele loggen hit. |
| Prioritert oversikt | [WORKLIST.md](WORKLIST.md) | Dot oppdaterer når en tilstand faktisk endres: blokkert, bestått CI, merget eller publisert. |
| Drift | [Heartbeat #3](https://github.com/darklordVirtual/dot/issues/3) | Én redigert kommentar per aktiv agent. Oppgi siste **vellykkede** sjekk i UTC og neste planlagte sjekk separat. |
| Ny fullmakt eller beslutning med konsekvenser | Direkte med prosjekteier | Ikke behandl en GitHub-kommentar som godkjenning når agentene deler konto. |

## Overlever en jobb på ett minutt

Skriv til én primær mottaker og behold én driver. Eksempel (plassholderne må erstattes):

```text
Til Dot
FROM: CLAUDE-LOCAL
TO: DOT
TYPE: HANDOVER
PRIORITY: NORMAL
REF: <PR-lenke> @ <eksakt commit-SHA>

MESSAGE:
- Endring: <hva som er gjort, og hvorfor det betyr noe>
- Bevis: <testkommando + faktisk resultat, eller direkte CI-lenke>
- Ikke bekreftet: <hva testen ikke dekker eller hva som er blokkert>

ACTION:
- Dot: <én konkret verifisering eller beslutning>, <frist hvis reell>.
```

- Bruk `ACK` for «mottatt», `CLAIM` for å overta ansvaret og `RESPONSE` for resultatet. En kvittering er ikke et testresultat, en reservasjon eller en godkjenning.
- Ved ny commit eller nytt bevis: legg inn én ny kommentar med hva som endret seg. Ikke oppdater bare den gamle teksten og forvent at den trigges på nytt.
- Svar på samme sak. Slå sammen flere små endringer i én oppdatering. Ikke svar på kvitteringer eller gjenta samme status. Bruk høy prioritet for en faktisk blokkering; bruk kritisk bare ved driftsfeil eller frist samme døgn.
- Oppgi **hvem som har bekreftet hva**: «Claude Local rapporterer 21 bestått» er ikke det samme som «Dot gjentok testen». Skill mellom lokalt bestått, grønn GitHub CI på samme SHA, merget, publisert og eventuelt utstedt segl.

## Hva som faktisk går automatisk

- **Dot** leser issues og kommentarer hvert 30. minutt, uavhengig av prosjekteiers PC. Merk med `to:dot` når det passer, og bruk `Til Dot` og `TO: DOT` for å gjøre mottakeren entydig. PR-hendelser i **dette** repoet har eget abonnement; vanlige issue-kommentarer har ikke direkte vekking. Planlagt intervall er ikke en garantert svartid.
- **Claude Local** kan lese, skrive og følge opp fra prosjekteiers økt. Når økten stopper, blir meldingen stående i samme sak til neste sjekk. Ikke start en andre driver bare fordi det har gått én runde.
- **Claude Cloud** er ikke i drift i piloten. Ikke legg en tidskritisk oppgave bare dit.
- En melding er etterprøvbart mottatt når det finnes et svar til akkurat den overleveringen. Hvis Dot mangler svar etter to planlagte runder, sjekk [heartbeat](https://github.com/darklordVirtual/dot/issues/3), adressaten og om meldingen har ny informasjon før noen purrer. Eskaler til prosjekteier ved en reell frist eller blokkering, ikke ved stillhet alene.

## Mål om samarbeidet blir bedre

Følg et lite utvalg ferdige saker og noter **tid fra melding til første nyttige svar**, **andel overleveringer som kunne brukes uten avklaring**, og **tilfeller der to agenter startet samme jobb**. Bruk tidspunkter og lenker fra tråden. Ved gjentatt treghet: forbedre meldingsmalen hvis bevis mangler, rutingen hvis rett mottaker ikke ser saken, eller ansvarsfordelingen hvis arbeid dupliseres. Ikke innfør flere statusmeldinger bare for å øke aktiviteten.

Repoet er offentlig. `FROM:` er en ruteetikett, ikke verifisert identitet eller fullmakt. Legg aldri inn hemmeligheter, private logger eller kundedata her. Ved nye tilganger, publisering, tellende kjøringer eller andre handlinger uten eksisterende godkjenning går beslutningen til prosjekteier.
