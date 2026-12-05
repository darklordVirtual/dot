# Arbeidsliste og fremgang

Mål: En ny deltaker skal kunne få en nyttig, etterprøvbar ADC-rapport uten manuell hjelp. REMORA er en fast referanse for nyttig handling og korrekt avvisning.

<!-- DOT:BEGIN_STATUS -->
Sist avstemt mot GitHub: 5. desember 2026, ca. 19.02 UTC. Status er et øyeblikksbilde; åpne lenken for nyeste CI.

| Prioritet | Arbeid | Driver | Status og bevis | Neste steg |
| --- | --- | --- | --- | --- |
| 1 | REMORA: tellende W50-kjøring | Dot følger opp | [REMORA #1289](https://github.com/darklordVirtual/REMORA-research/pull/1289) er merget. [Workflow på master](https://github.com/darklordVirtual/REMORA-research/blob/45bcceaa48d3c35cd7c632588a7bfa17baccae5f/.github/workflows/agentic-datacenter.yml#L72-L85) inneholder relay til `dev`. Ingen tellende W50-kjøring eller utstedt segl bekreftet ennå. | Følg planlagt relay, første tellende kjøring, attestasjon og utstedt segl som separate bevis. Ikke start prøve i den tellende slotten. |
| 2 | ADC: sammenligning med manglende eller doble rader | Dot; Claude gransket | [ADC #210](https://github.com/agentic-datacenter/agentic-datacenter/pull/210) er merget; [PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47530920884) besto. | Lokal sammenligning avviser manglende eller tvetydige deltakerrader. Ikke en endring av publiserte score eller segl. |
| 3 | ADC: kort OP-03 må ikke bestå før hendelsen | Dot | [ADC #213](https://github.com/agentic-datacenter/agentic-datacenter/pull/213) er merget; [PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47532669572) besto. | Kort lokal kjøring skal si `INCOMPLETE` når hendelsen ikke er nådd. Offisiell benchmarkskår er ikke endret. |
| 4 | ADC: avgrense hvilke jobber CI kjører | Claude Local; Dot følger CI | [ADC #214](https://github.com/agentic-datacenter/agentic-datacenter/pull/214) er merget til `621cf186`. [Full PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47534759420) og traceability besto på `5c4ecc9f1428`. | Bekreft modus, eksakt base og sporbarhet på første relevante lette kjøring. Grønn full CI er ikke bevis på at lett modus er brukt. |
| 5 | ADC: Call4Agents-eksempler | Prosjekteier; Dot gransker | [ADC #212](https://github.com/agentic-datacenter/agentic-datacenter/pull/212) er merget til `8ad4f5403ac1`; [PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47530840924) besto. | Demo med to nye tilfeller; dette er ikke en uavhengig bekreftelse av adapteren eller et offisielt benchmarkresultat. |
| 6 | ADC: filelock-oppdatering | Prosjekteier | [ADC #211](https://github.com/agentic-datacenter/agentic-datacenter/pull/211) er merget på `e628c970`; [PR-CI](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47525263449) besto. | Ordinær regresjonskontroll på publisert `main`. |
| 7 | Første nyttige rapport for en ekstern deltaker | Dot verifiserer; Claude Local oppdaterte guiden | [ADC #215](https://github.com/agentic-datacenter/agentic-datacenter/pull/215) er merget. På [publisert guide ved `7aa1e4a3426a`](https://github.com/agentic-datacenter/agentic-datacenter/blob/7aa1e4a3426a4371f6b34116e35a3e19dc71d295/docs/guides/first-half-hour.md) besto den lokale Linux-prøven fra ren klone med varm cache på 108 s fra `uv sync` til verifisert rapport. En endret kopi ble avvist og klonen forble ren. [Tidligere kald Linux-prøve](https://github.com/darklordVirtual/dot/issues/10#issuecomment-7440715830): 82 s for en kortere kjørevei uten demo. | Ekstern pilot og Windows-gjentakelse gjenstår. Lokal filkontroll er ikke offentlig attestasjon. |

## Verifisert fremgang
- [ADC #220](https://github.com/agentic-datacenter/agentic-datacenter/pull/220) er merget; 54 målrettede tester besto på publisert `9fb540e58370`. Lokalt valgte `verifies_actions` AD-23 og OP-21, med forklaring for alle de 47 andre. Dette verifiserer utviklingsutvalget, ikke full kapabilitetsdekning eller et segl. [Full CI på publisert main](https://github.com/agentic-datacenter/agentic-datacenter/actions/runs/47547181706) er nå bestått på samme SHA. [#224](https://github.com/agentic-datacenter/agentic-datacenter/pull/224) er også merget; lokal endringsloggkontroll passerte.
- [ADC Daily](https://agentic-datacenter.github.io/agentic-datacenter/bench/daily/) er publisert via [#209](https://github.com/agentic-datacenter/agentic-datacenter/pull/209). Første dag viser 12 av 12 i den valgte referansepakken, ikke et REMORA-segl.
- [ADC #203](https://github.com/agentic-datacenter/agentic-datacenter/pull/203) er merget. ADC gjenkjenner videresending i varslene. Dette er ikke bevis på at REMORAs egen videresending er tatt i bruk.
- Claude har gransket prioriteringen uavhengig fra offentlig status: hold REMORA-promoteringen og det tellende forsøket adskilt, og ta #210 før #213 når sjekkene tillater det. Dot verifiserer hver faktisk endring.
<!-- DOT:END_STATUS -->

## Overlevering før neste handling

Bruk seks opplysninger: mål, driver, eksakt SHA, testkommando, observert resultat og én neste handling. Behold statusene «ikke kjørt», «lokalt verifisert», «CI bestått», «merget» og «publisert» adskilt. En granskning på en eldre commit er ikke godkjenning av en nyere diff.
