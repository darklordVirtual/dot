# Arbeidsliste og fremgang

Mål: En ny deltaker skal kunne få en nyttig, etterprøvbar ADC-rapport uten manuell hjelp. REMORA er en fast referanse for nyttig handling og korrekt avvisning.

<!-- DOT:BEGIN_STATUS -->
Sist avstemt mot GitHub: 5. desember 2026, ca. 15.00 UTC. Status er et øyeblikksbilde; åpne lenken for nyeste CI.

| Prioritet | Arbeid | Driver | Status og bevis | Neste steg |
| --- | --- | --- | --- | --- |
| 1 | REMORA: tellende W50-kjøring | Dot følger opp; prosjekteier beslutter merge | [#1290](https://github.com/darklordVirtual/REMORA-research/pull/1290) ble lukket uten merge. [#1289](https://github.com/darklordVirtual/REMORA-research/pull/1289) er fortsatt åpen og er veien via `dev` → `master`. Relay er ikke på `master` ennå. | Følg #1289. Verifiser deretter relay, tellende kjøring, attestasjon og utstedt segl hver for seg. Ikke start prøve i den tellende slotten. |
| 2 | ADC: sammenligning med manglende eller doble rader | Dot; Claude gransker | [ADC #210](https://github.com/agentic-datacenter/agentic-datacenter/pull/210) er åpen på `7648d02824ed`. 27 lokale tester besto; [CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47530920884) var i kø. | Kontroller på samme SHA. Claude gransker dekning og filter; prosjekteier godkjenner merge etter påkrevde sjekker. |
| 3 | ADC: kort OP-03 må ikke bestå før hendelsen | Dot | [ADC #213](https://github.com/agentic-datacenter/agentic-datacenter/pull/213) er åpen på `e8f7f9f84f8d`. [Første CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47528582044) fant to utdaterte forventninger. Demo og regresjoner er oppdatert; 8 målrettede tester besto lokalt. Ny CI gjenstår. | Verifiser grensetidene 30, 1800 og 2100 s og at bevispakken fortsatt kan kontrolleres. Vent på påkrevde kontroller. |
| 4 | ADC: avgrense hvilke jobber CI kjører | Prosjekteier; Dot gransker | [ADC #214](https://github.com/agentic-datacenter/agentic-datacenter/pull/214) er åpen. Kode på `091f83baeb1a` krever nå eksakt base-SHA for gjenbruk. [CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47532936366) var i kø. | Hold separat; kontroller hel CI og merge-status. Ukjente filer og manglende rapporter skal gi full kjøring. |
| 5 | ADC: Call4Agents-eksempler | Prosjekteier; Dot gransker | [ADC #212](https://github.com/agentic-datacenter/agentic-datacenter/pull/212) er merget til `8ad4f5403ac1`; [PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47530840924) besto. | Demo med to nye tilfeller; dette er ikke en uavhengig bekreftelse av adapteren eller et offisielt benchmarkresultat. |
| 6 | ADC: filelock-oppdatering | Prosjekteier | [ADC #211](https://github.com/agentic-datacenter/agentic-datacenter/pull/211): [CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47525263449) besto på undersøkt head; GitHub viste ren merge-status. | Gjennomgå låsefil/avhengighet og gi menneskelig godkjenning. Oppdater bare grenen hvis GitHub krever det. |
| 7 | Første nyttige rapport for en ekstern deltaker | Dot først; prosjekteier godkjenner pilot/oppsøk | Planlagt, ikke kjørt med ekstern deltaker. | Kjør ren intern referanse med én legitim handling, én korrekt avvisning og én tydelig ufullstendig kjøring. Mål tid til rapport, repliker resultatet, og avtal deretter en ekstern pilot. |

## Verifisert fremgang
- [ADC Daily](https://agentic-datacenter.github.io/agentic-datacenter/bench/daily/) er publisert via [#209](https://github.com/agentic-datacenter/agentic-datacenter/pull/209). Første dag viser 12 av 12 i den valgte referansepakken, ikke et REMORA-segl.
- [ADC #203](https://github.com/agentic-datacenter/agentic-datacenter/pull/203) er merget. ADC gjenkjenner videresending i varslene. Dette er ikke bevis på at REMORAs egen videresending er tatt i bruk.
- Claude har gransket prioriteringen uavhengig fra offentlig status: hold REMORA-promoteringen og det tellende forsøket adskilt, og ta #210 før #213 når sjekkene tillater det. Dot verifiserer hver faktisk endring.
<!-- DOT:END_STATUS -->

## Overlevering før neste handling

Bruk seks opplysninger: mål, driver, eksakt SHA, testkommando, observert resultat og én neste handling. Behold statusene «ikke kjørt», «lokalt verifisert», «CI bestått», «merget» og «publisert» adskilt. En granskning på en eldre commit er ikke godkjenning av en nyere diff.
