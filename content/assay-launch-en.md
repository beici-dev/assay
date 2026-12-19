# Assay: treating refusal as the deliverable of a research workflow

Generating a paper is no longer the bottleneck. Checking it is. Assay is a small orchestration layer that connects four independent verification tools to one protocol and emits a single auditable verdict. It does not write papers and does not reimplement a statistical method.

The protocol defines four stages: `numbers` checks that every decimal in the manuscript is rendered from a named slot in a results file; `claims` checks provenance and reporting rules, such as an AUC reported without a split strategy; `bench` runs deterministic geoscience microtasks with no LLM judge; and `pipeline` reads research-stage state and gate verdicts. Each stage is `pass`, `fail`, or `skip`. A skip must carry a reason and a fix. Any failure rejects the project; all passes accept it; a mix of passes and skips yields PARTIAL.

The reference implementation is a zero-dependency Python CLI. claimforge, sciagent, geoveribench, and op1-pipeline stay in separate repositories under separate licences. Assay composes them through subprocesses. That separation is deliberate: the audit value comes from independence.

In the paper build, claimforge checked 31 numbers with 0 unexplained. `assay verify paper` returned PARTIAL: numbers and claims passed, pipeline was skipped because no `pipeline/state.json` was present. The audit benchmark has 14 cases (5 reject, 4 warn, 5 pass). The reference auditor caught all 5 reject cases with 0 misses, produced 2 false rejects, and matched the expected verdict in 11 of 14 cases. Both false rejects are recorded as known rough edges, not deleted. On a 26-stage research project, all three stages passed; the first build without an allowlist was rejected and passed only after derived constants and version strings were listed.

The limits are explicit. Provenance is not truth. The claim rules match English wording only. Fourteen cases and one reference auditor are not enough to rank auditors, and the rules, cases, and auditor share an author. The work is a non-peer-reviewed working paper.

Version DOI: `10.5281/zenodo.25430550`. Concept DOI: `10.5281/zenodo.25430549`.

https://github.com/beici-dev/assay
