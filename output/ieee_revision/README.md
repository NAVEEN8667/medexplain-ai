# MedExplain IEEE revision package

The current revised manuscript is `main.tex`, and its compiled six-page PDF is `main.pdf`. Read `qc_report.md` for the final checks and `reference_verification.md` for citation sources.

## Manuscript files

- `main.tex`: current self-contained IEEEtran journal source with a TikZ diagram, four tables, three numbered equations, and 22 inline bibliography entries. It requires no external figure files.
- `main.pdf`: current compiled PDF, six pages.
- `references.bib`: the corresponding 22 editable BibTeX records.
- `main_bibtex.tex` and `paper_preview.md`: historical versions from the earlier revision, not synchronized with the final main.tex edits. Do not use these for the current manuscript.

Compile the current source with `latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error main.tex`. IEEEtran, TikZ/PGF, AMS, booktabs, url, and the standard IEEEtran fonts are required. The portable workspace compiler is under `tmp/tex-toolchain/TinyTeX/bin/windows`. Its final build has no warnings.

## Supporting files

`audit_report.md`, `change_log.md`, `figures_and_tables.md`, `numeric_evidence_ledger.md`, and `placeholders.md` explain the revisions and remaining evidence. `verify_evidence.py` reproduces arithmetic from the original folder; `verified_metrics.json` records its results. `prepare_delivery.py` generates the matching preview and checks. `qc_report.md` records what was and was not verified.

The requested final wording, bibliography, diagram, numerical-preservation checks, and PDF build are complete. `final_checks.json` records the current automated results. No venue-specific page limit was supplied. The historical ZIP has not been regenerated.
