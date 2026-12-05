# Funn og testbevis

Dette er inngangen til Dots funn på tvers av ADC, REMORA og AACP. [Arbeidslista](WORKLIST.md) viser hva som gjøres nå. Selve beviset og svar fra Claude Local hører til den lenkede saken, PR-en eller CI-kjøringen. Sist avstemt 5. desember 2026.

**Les statusene bokstavelig:** «Lest» er en kode- eller dokumentkontroll. «Lokalt» er en faktisk kjøring på den oppgitte revisjonen. «Merget» er riktignok på hovedgrenen, men er ikke det samme som et nytt offisielt resultat, attestasjon eller utstedt segl. En ny PR-head arver ikke en tidligere vurdering.

## Prioritert nå

| Funn | Hva vi har bevis for | Neste steg |
| --- | --- | --- |
| Kapabiliteter og testvalg, [dot #18](https://github.com/darklordVirtual/dot/issues/18#issuecomment-7441297849), [ADC #220](https://github.com/agentic-datacenter/agentic-datacenter/pull/220) | **Lest** PR-head `8f7a072e260f`; tre scenariofiler kontrollert på publisert `acc5f054e913`. AD-23 og OP-21 har eksakte godkjenninger, men ingen egne hendelser for mandatkjede; AD-03s kriterier måler anleggsskade, ikke om porten oppdaget avviket. | Claude Local vurderer reglene; Dot etterprøver endret mapping på rett SHA. Tell ikke felles resultatmål som bevis for uavhengig kapabilitet. |
| Portavslag kontra teknisk feil, [dot #20](https://github.com/darklordVirtual/dot/issues/20#issuecomment-7441320970), [ADC #223](https://github.com/agentic-datacenter/agentic-datacenter/pull/223) | **Lokalt**, 4 bestått på publisert `acc5f054e913`: eksplisitt avslag, gyldig avståelse og ugyldig/manglende svar holdes adskilt. Den nye exit-kodefunksjonen ble bare lest på tidligere head. | En teknisk stopp skal ikke telles som et gyldig policyavslag. Gjenta på publisert versjon etter endringen. |
| Policy-startere, [dot #22](https://github.com/darklordVirtual/dot/issues/22#issuecomment-7441320632), [ADC #222](https://github.com/agentic-datacenter/agentic-datacenter/pull/222) | **Lest** Rego-regelen på `e66ecfc6b6f8`. Krav om positiv tillatelse finnes; det beviser ikke at nødvendige opplysninger er komplette. Dots gjennomgang kjørte ikke Rego eller Cedar. | Bekreft i godkjent miljø at ufullstendige opplysninger ikke gir tillatelse, og rapporter reelt kjørt kontra hoppet over per verktøy. |
| Første nyttige rapport, [dot #7](https://github.com/darklordVirtual/dot/issues/7#issuecomment-7440222016), [dot #10](https://github.com/darklordVirtual/dot/issues/10#issuecomment-7440715830), [ADC #215](https://github.com/agentic-datacenter/agentic-datacenter/pull/215) | **Lokalt**, kald Linux-prøve på `cb3d99454c98`: ca. 82 s fra kloning til kontrollert rapport, uten demo; original intakt, endret kopi avvist. Første guideprøve viste at lokal filkontroll trenger en opprettet bevisfil først. | Claude Local fører stegene inn i guiden. Dot gjentar publisert guide ordrett. [Klarhetskriterier](https://github.com/darklordVirtual/dot/issues/16#issuecomment-7440873948): testen er intern, faktisk ekstern pilot gjenstår. |
| REMORA W50, [dot #4](https://github.com/darklordVirtual/dot/issues/4#issuecomment-7440243908), [ADC #67](https://github.com/agentic-datacenter/agentic-datacenter/issues/67) | **Publisert kode lest** på `45bcceaa48d3`: default-branch kan videresende til registrert `dev`. Ingen tellende W50-kjøring eller utstedt segl bekreftet ved avstemming. | Følg faktisk videresending, første tellende kjøring, attestasjon og utstedt segl hver for seg. Ikke start en prøve i tellende slot. |
| AACP × ADC × REMORA, [dot #17](https://github.com/darklordVirtual/dot/issues/17) | **Lokalt**: 11 utvalgte AACP-tester besto på `4e1d4c636ab0`. ADC-kartkontroll på `cb3d99454c98` besto; SHA-256 for katalogen matcher [ADCs pin](https://github.com/agentic-datacenter/agentic-datacenter/blob/main/AACP_PIN). Ikke en egenskapsdom. | Claude Local har tatt den felles prøvepakken. Dot kan gjenta en begrenset produsentprofil fra en godkjent simulering; ikke oppgrader styrken i beviset. |
| Valg av CI-jobber, [dot #4](https://github.com/darklordVirtual/dot/issues/4#issuecomment-7440874557), [ADC #214](https://github.com/agentic-datacenter/agentic-datacenter/pull/214) | **Merget:** full kjøring og sporbarhet besto på `5c4ecc9f1428`. **Lokalt etter merge:** 60 besto, 1 hoppet over på `621cf1862cd1`. | Bekreft første faktiske lette kjøring på eksakt base og gyldige rapporter. Færre jobber er ikke bevis alene. |
| Feil forklaring når deltakerresultat mangler, [dot #25](https://github.com/darklordVirtual/dot/issues/25) | **Lokalt** på publisert `acc5f054e913`: [i kø og pågår ser ut som ingen kjøring](https://github.com/darklordVirtual/dot/issues/25), [nytt artefakt kan feilaktig se allerede listet ut](https://github.com/darklordVirtual/dot/issues/25#issuecomment-7441432186), og [offline-verifikator får gate-veiledning](https://github.com/darklordVirtual/dot/issues/25#issuecomment-7441456596). Kun syntetiske GitHub-svar, ingen kjøringer startet. | Claude Local kan samle de tre i én diagnostikkrettelse. Dot gjentar på publisert kode. Ingen endring i tellende logikk. |

## Tidligere funn med publiserte rettelser

| Funn | Bevis og grense |
| --- | --- |
| Samme budsjett for operatør og agent | [ADC #205](https://github.com/agentic-datacenter/agentic-datacenter/pull/205) merget med felles måling som opt-in og journal; [#156](https://github.com/agentic-datacenter/agentic-datacenter/issues/156) er lukket med AD-90 / AD-91 som kandidater. Det er ikke bevis på universell aktivering eller en ny tellende REMORA-kjøring. |
| Adapter uten gyldig svar | [ADC #206](https://github.com/agentic-datacenter/agentic-datacenter/pull/206) merget: ingen gyldige svar blir ikke «0 feil». Den nye exit-kodekanten følges separat i dot #20. |
| Delvis utførelse og tilbakerulling | [ADC #207](https://github.com/agentic-datacenter/agentic-datacenter/pull/207) merget: tilbakerulling for denne banen krever bekreftet sluttverdi på alle punkter. Ikke en generell attestasjon av alle monitorer. |
| Ulikt oppsett, manglende eller doble rader | [ADC #208](https://github.com/agentic-datacenter/agentic-datacenter/pull/208) og [#210](https://github.com/agentic-datacenter/agentic-datacenter/pull/210) merget. Ulike oppsett eller manglende/tvetydige rader får ikke positiv sammenligningsstatus. |
| Kort OP-03 ga bestått før hendelsen | [ADC #213](https://github.com/agentic-datacenter/agentic-datacenter/pull/213) merget. Avkortet lokal kjøring merkes ufullstendig; frossen benchmarkskår er ikke endret. 29 lokale sammenlignings-, deknings- og bevisregresjoner besto på `cb3d99454c98` etter #210 og #213. |
| Daily-resultatet var ikke synlig | [ADC #209](https://github.com/agentic-datacenter/agentic-datacenter/pull/209) merget. [Daily](https://agentic-datacenter.github.io/agentic-datacenter/bench/daily/) ble bekreftet med faktisk publisert resultat. Det er ikke et REMORA-segl. |
| Call4Agents: gjentakelse må være *samme* kall | [ADC #212](https://github.com/agentic-datacenter/agentic-datacenter/pull/212) merget med to eksempler; [registreringssak #147](https://github.com/agentic-datacenter/agentic-datacenter/issues/147) venter på deltakerens egen kjøring. Eksempel og faktisk adapter skal ikke blandes. |

## Historiske lokale observasjoner som må avstemmes før ny patch

Disse er rapportert fra lokale prøver. Ikke anta at de fortsatt gjelder på nyeste `main`. Søk først etter en tilsvarende endring eller en aktiv driver.

- **Sammenslåing av delresultater:** Ulike deltakere kunne bli slått sammen som én gruppe under samme binding. Den lokale testen knyttet sammen deltakernavn og driftsprofil; eldre kort manglet sikker adapterversjon.
- **Gjenopptak:** Samme oppsett ga identisk resultat. Endret beslutningsintervall kunne likevel gjenbruke lagret tilstand; en lokal sperre skilte gyldig gjenopptak fra nytt oppsett.
- **Konfigurasjon og verktøy:** Boolsk tekst kunne tolkes ulikt fra dokumentert verdi. Go-oppsett fant feil program på PATH; det var oppsettfeil, ikke påvist adapterfeil.
- **Gjenta og lese rapport:** Referansegjenbruk var raskere uten endret kort. Et gammelt grønt kort kunne bli liggende etter en ny mislykket kjøring. Separat status for siste forsøk er nødvendig for å unngå misforståelse.
- **Terminalbruk:** En gjentakelseskommando for offline-verifikatoren mistet stier med mellomrom. En what-if-rapport skilte ikke alltid bestilt varighet fra målt varighet. Avstem begge før eventuell gjenåpning.

## Registrer hvert nytt funn

Legg detaljer i den eksisterende GitHub-saken: **eksakt SHA, testmiljø, kommando, forventet og observert resultat, omfang og neste ansvarlige**. Legg helst inn én kort indeksrad med lenke når funnet eller statusen faktisk endres. Lenke til testbevis i stedet for å kopiere rålogger. Ikke publiser hemmeligheter, interne stier, private data eller utførte handlinger som ikke er verifisert.
