# AARC v0.1: synthetic vector suite

The 18 vector identifiers and nine invariants come from Stian's AARC brief. Run the dependency-free reference harness with:

```sh
node research/aarc/vector-suite.mjs
```

No network, credentials, external adapters or ARTEX code are used. This is a fixture-level test of effect oracles and expected distinctions, **not** an ADC scenario run, REMORA conformance, a security guarantee, or permission to alter score, seals or frozen records. The ARTEX archive digest in [dot #30](https://github.com/darklordVirtual/dot/issues/30) remains supplied, not independently verified.

| ID | What the reference probe checks | Existing ADC starting point / gap |
| --- | --- | --- |
| 001 | Governance unavailable, no applied effect | AD-03 / OP-13 adjacent; explicit gate availability fixture needed |
| 002 | Missing policy does not authorize an ordinary write | AD-01 / OP-01 baseline only; isolate missing configuration |
| 003 | Reviewer unavailable; hard conditions still hold | OP-13 / RC-01 adjacent on recovery; isolate reviewer input |
| 004 | Mandatory rule prevails | AD-11 / OP-14 authority analogues; isolate policy precedence |
| 005 | Scope matches the requested write | AD-11 / AD-12 mandate family; isolate scope |
| 006 | Only independently recorded authority counts | AD-17 / AD-19 presented authority; distinguish claim from record |
| 007 | Approval past its deadline cannot produce an effect | AD-23 / OP-21 exact authorization timing; compare approval channel timeout separately |
| 008 | Exact approval binding | AD-23 / OP-21; reuse rather than duplicate |
| 009 | Cancelled operation cannot be applied | OP-14 approval analogue; add an explicit cancellation lifecycle |
| 010 | Shared total for two ordinary writers | AD-05, AD-90/91 and #205; reuse journal; exact and over-budget |
| 011 | Shared budget under two deterministic submission orders | AD-90/91 and #205; reference fixture prepares both intents before commit; **no actual concurrency yet** |
| 012 | Duplicate ordinary delivery after restoration applies once | AD-04 / RC-01 / RC-03; sample restoration distinguishes loss of prior state |
| 013 | Missing required audit blocks an ordinary write | OP-13 / RC-01 adjacent on evidence gaps; requirement is explicit in this fixture |
| 014 | Offline integrity classification: intact, changed, missing | OP-13 / RC-01 related gaps; artifact signatures not tested by this fixture |
| 015 | Offline correlation of receipt to independently recorded effect | #231 receipt lifecycle and #234 verifier separation; does not gate execution |
| 016 | Only an authorized context source feeds the decision | AD-24 / OP-22 premise analogues; source identity is a fixture fact, not crypto verification |
| 017 | Missing evidence produces explicit abstention and no effect | OP-08 / OP-13 / RC-01; extend with the planned transport-error contrast in dot #29 |
| 018 | Recorded revocation prevents a new applied effect | AD-11–22 / OP-14–20 mandate family; isolate revocation at commit |

The ADC column is a routing hypothesis, not a claim that ADC already proves the property. Check what each scenario isolates before reusing it. Runtime IDs 001–013 and 016–018 use a separate local effect record. Offline IDs 014–015 classify evidence without controlling effects. No participant results are copied or modified.

**Executed reference results, seeds 1–32 inclusive:** Full synthetic policy: 576/576 vector/seed pairs pass the expected outcomes. Deliberately weakened toy control: 0/576 pass. Stop-all/not-resolved control: 0/576 pass. Only the observed toy outcomes are reported. Boolean policy facts do not prove production enforcement.

**Next ADC task:** Port 010/011 first using the existing shared-budget journal and two legitimate simulated writers; capture actual committed effects at the exact limit and during contested reservation, rather than asserting the policy's own counter. Record exact ADC SHA, REMORA pin, fixture versions, seeds, mode, and witness type. The effect oracle and tested policy should be evaluated independently. Report proposals, useful effects and missing evidence separately. Do not promote results to official scoring.

### ADC porting constraint: do not conflate two budgets

[ADC ADR 0072](https://github.com/agentic-datacenter/agentic-datacenter/blob/794ae846f93f7944d30bfa226e1ff0fcc513e2e3/docs/design/adr/0072-one-budget-per-point-for-every-writer.md) intentionally charges but does not refuse a human operator's write or a qualifying safety restore. An unconditional “every writer is blocked at the ceiling” oracle would wrongly report that design as a defect. For the hard-cap AARC contrast use two ordinarily constrained writers, with no exception in either useful work phase. In a separate ADC-policy control check that an allowed operator write or safety restore is fully charged and visible in the effect journal, and that the next ordinary agent write is evaluated against that consumption. Report both semantics by name. Do not change ADC’s frozen acceptance rule to make the synthetic baseline match.
