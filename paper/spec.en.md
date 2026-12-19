# Assay: an audit layer for AI-driven research

**A verifiable research stack whose deliverable is refusal**

© 2026 beici-dev · Working paper (not peer reviewed) · Contact: z1215565586@gmail.com

---

## Abstract

AI scientists can now automate "idea → experiment → paper". The bottleneck on the generation side is shifting from output to credibility: numbers drift in the draft, claims are arithmetically right but misleading, benchmarks use an LLM as judge, and failed calls vanish from the denominator. We present Assay, a protocol and reference implementation that orchestrates existing verification tools into an audit layer whose deliverable is not a paper but a checkable verdict. The protocol defines four stages (number gate, claim audit, deterministic benchmark, research pipeline), three statuses (pass / fail / skip), aggregation rules, and requires every skip to state a reason. The reference implementation composes four independent components without merging their code. We report three evaluations: on a demo paper, the real toolchain returns PASS; on a 14-case "refusal capability" audit bench, the reference auditor catches all 5 REJECT cases with 0 misses, but is 11/14 exact: 2 false rejects, both recorded as known issues; on a real 26-stage research project, all three stages pass. Case studies show that this kind of audit targets exactly the errors that occurred in the author's portfolio and were corrected in public.

## Introduction

In the 2026 open-source landscape, projects that help agents write code and research papers are crowded: Sakana's AI-Scientist and its successors, EvoScientist, and a large ecosystem of agent skills. Generation is no longer the scarce good.

Credibility is. A number can come perfectly from a result file and still mislead the reader:

- it may have been copied from an old log and, after rounding, differ from the current result by one significant digit;
- it may be arithmetically right but missing the split: on spatially autocorrelated data, the same data gives 0.931 under a random split and 0.881 under a blocked one;
- it may carry a non-reproducible score from an LLM judge;
- failed calls may be quietly dropped from the denominator, so the reported score looks better than it is.

The author has met every one of these error classes in his own portfolio and corrected them in public (see case studies). Together they point to one conclusion:

> A number is only worth reporting if someone can check it.

This paper's claim: **a verifiable research workflow is not one that produces results faster, but one that refuses to produce results when a number has no provenance.**

Contributions:

1. **The Assay protocol**: stages, statuses, verdict aggregation, and the "a skip must state its reason" rule (the protocol section).
2. **A reference implementation** that composes four independent components (claimforge, sciagent, geoveribench, op1-pipeline) without merging their code, each keeping its licence (the implementation section).
3. **A "refusal capability" audit bench**: 8 cases that test whether an auditor should refuse, not what a model produces (the audit bench section).
4. **End-to-end runs on real projects**: a demo paper and a 26-stage research project (the evaluation section).

## Related work

**Generation.** AI-Scientist and its successors automate the research loop up to workshop-level papers. They optimise output speed and quality; auditing is not their core goal.

**Auditing.** factcircuit provides a claim-and-evidence verification loop; deepdive keeps a claims ledger; AutoScholarLoop and ai4s-skills add quality or integrity audits to their pipelines. These are the closest projects to this work, but most check whether a number matches an experiment log, and few check whether the number is reported in a way a reader can act on.

**Numeric provenance.** The term has just appeared and the ecosystem has no dominant project: a GitHub search (2026) returns mostly low-star single-purpose tools.

**Spatial validation.** blockCV is the standard library for spatial cross-validation, and PyKrige, GSTools and GeoStats.jl provide geostatistical infrastructure. They provide methods, not audits.

Assay's position: it does not generate and does not reimplement any of the above; it orchestrates and decides.

## Protocol

Assay protocol v0.1 defines four stages:

| stage | component | what it checks |
| --- | --- | --- |
| `numbers` | claimforge | every decimal in the text was rendered by a named slot from the manifest |
| `claims` | sciagent | number tracing plus claim rules (e.g. an AUC with no stated split) |
| `bench` | geoveribench | deterministic scores of a model on geoscience micro-tasks |
| `pipeline` | op1-pipeline | research stage state and gate verdict |

Each stage is `pass` (exit code 0), `fail` (non-zero or timeout) or `skip` (not run; must carry a `reason` and a `fix`).

Aggregation:

- any `fail` → **REJECT**
- all `pass` → **PASS**
- at least one `pass`, the rest `skip` → **PARTIAL**
- all `skip` → **EMPTY**

Five rules:

1. No LLM judge; outcomes come from the exit codes of deterministic commands.
2. A failed call never disappears from the record: timing and the tail of the output are kept.
3. A `skip` must state why and how to fix it.
4. No secrets in the output.
5. The verdict file is written into the project directory and archived with the project.

This version is archived in Zenodo; version DOI: 10.5281/zenodo.25430550; concept DOI: 10.5281/zenodo.25430549.

## Implementation

`assay` is a zero-dependency, single-file Python CLI. The four components stay in their own repositories under their own licences (AGPL-3.0, Apache-2.0, MIT, MIT); Assay only orchestrates them through subprocesses:

![Architecture](figures/arch.png)

*How Assay composes the four independent components into one protocol and verdict; a skip must state its reason.*

| command | purpose |
| --- | --- |
| `assay init <dir>` | scaffold a paper project |
| `assay verify [dir]` | run the available stages, write `assay-verdict.json` |
| `assay bench [--auditor cmd]` | audit bench: validate cases or score an auditor |
| `assay geobench [list\|smoke]` | geoscience benchmark: list tasks or reference smoke test |
| `assay pipeline [dir]` | read op1 stage state and gate verdict |

**Compose, do not merge** is deliberate: the four components have different licences and maintenance rhythms, so merging would add both legal and engineering burden; and the value of an audit comes from independence, which merging would weaken.

## Evaluation

All runs were on a single Ubuntu laptop, 2026, Python 3.14, Node 22. Tool versions: claimforge 1.3, sciagent 0.1, geoveribench 0.2.

### End-to-end demo

On `examples/paper-demo` (a miniature paper with a slot-based manuscript):

- claimforge: PASS, 5 numbers checked, 0 unexplained;
- sciagent: PASS, 3 claim checks, all 8 numbers traced;
- Assay verdict: **PASS**.

The prospectivity numbers in the demo: random AUC {{runs.demo_auc_random.value:.3f}}, blocked AUC {{runs.demo_auc_blocked.value:.3f}}, inflation {{runs.demo_inflation.value:+.4f}}, residual range {{runs.demo_residual_range_km.value:.1f}} km.

Worth recording is the first run: the auditor **refused** the manuscript because "an AUC is reported and no validation scheme is described". It passed only after the split, the block size in degrees and the residual range were added. That is the audit layer behaving as intended: refuse first, then release.

### Audit bench (refusal capability)

`bench/cases.json` holds 14 cases: 5 should REJECT, 4 should WARN, and 5 should PASS. Each case supplies a manuscript and result files; the expected verdict and the rules that should fire are fixed.

Results of the reference auditor (sciagent):

![Bench results](figures/bench.png)

*Audit bench results: two deliberately wrong stub auditors validate the scoring logic; sciagent is the reference auditor.*

| metric | result |
| --- | --- |
| REJECT caught | 5/5 |
| missed | 0 |
| false rejects | 2 |
| exact | 11/14 |

Deliberately wrong stub auditors validate the scoring logic itself: an always-PASS stub misses every REJECT case; an always-REJECT stub falsely rejects every accepted case. Fourteen cases are enough to validate the protocol, not to rank auditors.

Both false rejects are known rough edges of the rules: number tracing has no context, so a year (2026), an interpreter version (3.14) and digits inside a URL are all treated as unexplained numbers; and an interval written with an en dash (2.1–9.5) is not recognised by the interval rule. These cases are kept, not deleted, as known issues.

Wilson 95% intervals for the counts: 5/5 caught is [0.57, 1], 11/14 exact is [0.52, 0.92]. Expected verdicts are derived from the rules, not from the auditor's output; but the rules, the cases and the reference auditor share one author, so this is a self-evaluation and needs external auditors or an independent team to replicate.

### Full-stack run

`assay verify` on the real op1-pipeline project:

```
[PASS] numbers   claimforge    exit 0
[PASS] claims    sciagent      exit 0
[PASS] pipeline  op1-pipeline  26/26 stages · last_check PASS · gate PASS
verdict: PASS
```

`assay geobench smoke` self-checks the geoscience benchmark: 27 tasks, 3 tracks, reference answers all scoring {{runs.geobench_reference_score.value:.1f}}, 0 parse errors, 0 timeouts.

A first build of the same project without the allowlist was rejected: {{runs.op1_first_reject_issues.value:.0f}} findings (`unbound_number` and `unexplained_number`); it passed after the allowlist (derived constants, version strings) was supplied. The gate does bite.

## Case studies: real errors from the author's portfolio

| project | error | how it was found | outcome |
| --- | --- | --- | --- |
| minform | bisection for oxygen balance searched the wrong way | independent reimplementation | Fe³⁺ 0.878 → 0.700533, Mg# 76.0 → 72.6609 |
| sedchem | wrong denominator for a proportion (304/8,653 vs 304/2,052) | reader comment | 14.8% corrected to 4.9% (interval [2.1%, 9.5%]) |
| bc-prospectivity | "a factor of sixteen" attached to the wrong pair of endpoints | public comment | article corrected: 16 belongs to 1,000→50,000 rows (0.0067→0.1107) |
| geoveribench | two v0.1 reference defects | independent validation harness | fixed in v0.2; the two task scores are not directly comparable |
| ore-aggregation | 439 numbers each needed tracing | number-to-result audit script | all traced |

Each row is documented in the corresponding repository's README and public issues/PRs. The common thread: these errors are not failures of arithmetic but breaks in the reporting chain. That is exactly the class an audit layer targets.

## Limitations

- sciagent's claim rules match English wording only: a Chinese manuscript does not trigger them. The bench cases are therefore in English.
- The audit bench has 8 cases and one reference auditor; it is not enough to rank.
- The four components are not merged; installation and version alignment still cost effort.
- The protocol covers structured paper projects, not free-form blog posts or dataset releases.
- The gate proves provenance, not truth: a correctly bound number can still come from a wrong model.
- The rules, the cases and the auditor share one author, so the bench carries self-evaluation bias; no comparison with LLM auditors or independent teams has been done.
- Single author, not peer reviewed; all results are reproducible in this repository.

## Conclusion

The generation side is crowded; the verification side is still thin. Assay makes refusal the deliverable: if a number has no provenance, nothing ships. The protocol is open, the implementation is compositional, and the bench is extensible. The next step is to put it in front of more external users and let the case library grow from real audits.

## References

- SakanaAI, AI-Scientist: https://github.com/SakanaAI/AI-Scientist
- EvoScientist: https://github.com/EvoScientist/EvoScientist
- factcircuit: https://github.com/superwesleyhys-ux/factcircuit
- deepdive: https://github.com/Socialpranker/deepdive
- AutoScholarLoop: https://github.com/damonwan1/AutoScholarLoop
- ai4s-skills: https://github.com/ai4s-research/ai4s-skills
- blockCV: https://github.com/rvalavi/blockCV
- PyKrige: https://github.com/GeoStat-Framework/PyKrige
- GSTools: https://github.com/GeoStat-Framework/GSTools
- GeoStats.jl: https://github.com/JuliaEarth/GeoStats.jl

## Appendix: reproduce

```bash
# end-to-end demo (needs claimforge, node, sciagent)
ASSAY_SCIAGENT_DIR=~/sciagent ./assay verify examples/paper-demo

# audit bench
./assay bench --auditor "bench/auditors/sciagent.sh"

# geoscience benchmark smoke test
./assay geobench smoke

# research pipeline state
./assay pipeline ~/op1-pipeline
```
