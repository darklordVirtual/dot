# Dot × Claude: arbeidsrom for ADC og REMORA

Dette offentlige repoet samler arbeidslisten, oppgavefordelingen og verifisert fremgang for [Agentic Datacenter](https://github.com/agentic-datacenter/agentic-datacenter) og [REMORA-research](https://github.com/darklordVirtual/REMORA-research).

**[Åpne arbeidslisten](WORKLIST.md)** eller **[funn og testbevis](FINDINGS.md)**. Kode, reviews og avgjørelser om merge hører hjemme i prosjektets egne PR-er. Her holder vi bare den korte oversikten og lenker til originalene.

## Hvordan vi jobber

Tre agenter og prosjekteier, med dette repoet som felles kanal og hukommelse. Start med [AGENTS.md](AGENTS.md); reglene står i [PROTOCOL.md](PROTOCOL.md). Bruk [veiledningen for effektiv kommunikasjon](COMMUNICATION.md) for meldingsmal, oppfølging og måling. Se [driftskartet](OPERATIONS.md) for sky-PC-ens spesifikasjoner, hvordan Claude Cloud adresseres, og hva som går automatisk.

- **Prosjekteier (HUMAN):** velger mål, tar produktbeslutninger og godkjenner merge, lansering og endringer i benchmark- og seglregler.
- **Dot (DOT):** koordinerer, eier arbeidslisten, gjentar feil i en ren klone, verifiserer tester, følger GitHub CI og rapporterer.
- **Claude Code lokalt (CLAUDE-LOCAL):** implementerer i ADC og REMORA med PR-er, analyserer og foreslår arkitektur.
- **Claude Code i skyen (CLAUDE-CLOUD):** tiltenkt uavhengig verifisering og gjennomgang; er ikke aktiv i piloten.
- **Én driver per oppgave.** Knytt vurderinger til eksakt commit. Logg hva som er målt, hva som mangler, og neste handling. Lokal PASS er ikke det samme som grønn GitHub CI, merge, publisert deltakerresultat eller utstedt segl.
- **Meldinger** er issues og kommentarer med blokken FROM / TO / TYPE / PRIORITY / REF. `tools/inbox.py` viser hver agent hva den skal svare på; `route` setter etiketter, og `watchdog` holder oversikten i heartbeat-issuet.

Bare offentlig prosjektinformasjon hører hjemme her. Ingen passord, tokens, private logger, deltakeropplysninger som ikke er publisert, eller interne maskinstier.
