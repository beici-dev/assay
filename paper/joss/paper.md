---
title: 'Assay: an audit layer for AI-driven research'
tags:
  - reproducibility
  - provenance
  - geoscience
  - research software
authors:
  - name: beici-dev
    affiliation: 1
affiliations:
  - name: Independent researcher
    index: 1
date: 20 December 2026
bibliography: paper.bib
---

# Summary

Assay is an open-source command-line tool that audits computational research projects before their numbers are treated as publishable. It composes four independent verification components behind a single protocol: a number gate that renders every decimal in a manuscript from a result file, a claim auditor that checks whether statements match those numbers, a deterministic geoscience benchmark that scores refusal behaviour without an LLM judge, and a reader for research-pipeline state. A run produces one machine-readable verdict (`PASS`, `PARTIAL` or `REJECT`) with per-stage exit codes, durations and reasons, and exits non-zero when a claim cannot be verified. Assay is written for researchers and research software engineers who use AI assistants for analysis and writing and want the audit trail to be independent of the generator.

# Statement of need

The bottleneck in AI-assisted science has moved from generation to trust. Four failure modes recur: numbers drift between drafts and result files; a claim is arithmetically correct but omits the split or denominator that produced it; a benchmark uses an LLM judge and cannot be reproduced; and failed runs silently disappear from the denominator [@peng2011reproducible]. Workflow managers and notebook tools record what ran, but none decides whether a manuscript's numeric claims are traceable to the results. Assay targets that decision. It is domain-agnostic but ships geoscience micro-tasks, because Earth science offers small, deterministically scorable tasks and a strong culture of provenance. The design goal is refusal: when a number has no source, Assay does not produce a draft.

# State of the field

Execution provenance is well served. Snakemake [@molder2021snakemake] and Nextflow [@ditommaso2017nextflow] make pipelines reproducible, notebook workflows keep code and output together [@rule2019ten], and community guides document the surrounding practices [@turingway]. What remains manual is the link from prose to result: deciding whether the number in a sentence is the number the analysis produced. Assay is complementary to workflow managers rather than a replacement; it consumes their outputs and audits the manuscript built on top. Its distinctive contribution is a protocol that combines numeric provenance, claim auditing, a deterministic domain benchmark and pipeline state in one verdict, together with an adversarial benchmark that scores the ability to refuse.

# Software design

Assay is a thin orchestrator over four repositories with different licences (AGPL-3.0, Apache-2.0 and MIT). We compose rather than merge: each component keeps its own repository, licence and release cycle, and Assay owns only the protocol and the verdict. A run writes `assay-verdict.json`, containing the protocol version and, for each stage, its status, exit code, duration and a tail of its output. Three decisions shape the design. First, a skipped stage must carry a reason and a remedy; silent success is treated as the main enemy of verifiability. Second, the verdict is explicitly bounded: the number gate proves provenance, not truth, and the benchmark measures refusal, not intelligence. Third, exit codes are CI-friendly (0 for `PASS`/`PARTIAL`, 1 for `REJECT`, 2 for usage errors), so the audit can gate a release. Releases are archived with a DOI and described with machine-readable metadata, following FAIR data practices [@wilkinson2016fair]. The tool requires Python 3.10+ and is tested with 15 automated tests covering the protocol, the gate and the verdict logic.

# Research impact statement

Assay is an early-stage project. Realized impact is currently a public MIT-licensed repository with tagged releases and a Zenodo archive (version DOI 10.5281/zenodo.25430550; concept DOI 10.5281/zenodo.25430549), use in the author's own geochemical research on lithium-clay and isotope data, and a public technical article describing the tool. We present this as credible near-term significance rather than broad adoption: the protocol, the 14-case adversarial audit benchmark and the deterministic geoscience tasks are reproducible materials that other groups can evaluate and extend. The project charter defines success as at least one external user (researcher, journal or team) adopting the verdict protocol.

# AI usage disclosure

Generative AI was used in the development of this software and in the preparation of this paper. Tool: OpenCode with the SubQ Savant 1.4 model, used for code generation and refactoring, documentation, and drafting and editing of the manuscript. All AI-assisted output was reviewed, edited and validated by the author, who ran the test suite and made the core design decisions.

# Acknowledgements

The author thanks the maintainers of claimforge, sciagent, geoveribench and op1-pipeline. No specific funding supported this work.

# References
