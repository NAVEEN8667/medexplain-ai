# Final manuscript verification

Checked 9 October 2026 against the current main.tex and exported main.pdf.

## Build and layout

- PASS: latexmk 4.88 with pdfLaTeX (TeX Live 2026) produced a six-page PDF.
- PASS: final main.log has no LaTeX warnings, undefined references/citations, overfull boxes, or underfull boxes.
- PASS: the built-in document-editor compiler also compiled the final source successfully.
- PASS: all six PDF pages were rendered with Poppler and visually inspected. The TikZ diagram, tables, author footnotes, equations, and bibliography are readable and within the columns.
- General IEEEtran journal format is retained. A journal's specific submission requirements have not been applied.

## Requested editorial changes

- Abstract rewritten into 171 words, leading with the problem and method and reporting the verified results. Raw English OCR text is explicitly identified as the readability baseline.
- Repeated caveats consolidated in Section VI. The requested repeated hedging phrases have zero occurrences.
- The term “project” has zero occurrences in main.tex. Hardware is described neutrally as a local laptop.
- AI disclosure names Antigravity and Codex/GPT Astra only, following the user's confirmation that no other tools were used.
- Related work expanded to six subsections covering health literacy, medical OCR, clinical NLP safety, grounding, model routing, and laboratory intervals.
- Figure 1 replaced with a TikZ block diagram showing processing stages and the single targeted retry.
- A retrospective match to MedlinePlus supports only the fasting-glucose fallback bounds, 70--99 mg/dL. No other range or alert rule is presented as externally validated.
- The earlier assertion that every author had already reviewed and approved submission was removed: the user's confirmation covered contribution to the implementation and manuscript, not final submission approval.

## Numerical verification

The saved-data verifier was rerun against the local CSV and JSON evidence. No cloud generation or new clinical experiment was performed.

All four table bodies and all three equations are byte-for-byte identical to the pre-edit source snapshot. Every original numeric token outside the replaced figure and bibliography is retained. The diagram's layout dimensions and the bibliography's expanded metadata are not research measurements.

Recomputed checks passed for:

- Sample size, deterministic selection, successful rows, and model-serving counts.
- Timing means, sample standard deviations, medians, interquartile ranges, and OCR time share.
- Readability means, sample standard deviations, paired differences, directions, and reported p-values.
- Grounding flags, binary label agreement, dictionary alias counts, selected retry counts, and mocked assertion outcomes.

The only added numeric tokens in the body outside the replacement figure are “28” in the CLSI standard identifier and “70”/“99” in the source-matched fasting-glucose interval. Existing software-version metadata is preserved as recorded; this is not an authentication of the historical environment.

## Language checks

Whole-word prose counts: we = 0; our = 0; us = 0; I = 0; group = 0; project = 0.

A full-source scan finds one literal “I” in the bibliography author initial “I. Ong.” This proper name is retained. The rendered IEEE Roman section/table numbers are structural labels, not first-person prose.

Occurrences of “does not establish,” “should not be interpreted,” “remains unestablished,” “rather than,” and “remain necessary to establish”: zero.

## Reference checks

- 22 unique in-text citation keys and 22 inline bibliography entries.
- No missing references, uncited entries, or duplicate keys.
- Bibliography order matches first citation order.
- The 22 keys also match the companion references.bib.
- No unresolved [VERIFY CITATION] entries.
- Reference-verification sources and their scope are recorded in reference_verification.md. The dataset's bibliographic metadata was independently confirmed through the official DataCite DOI registry; the license and generation description remain based on the user-supplied Kaggle record.

## Reproduction

The portable toolchain is stored under tmp/tex-toolchain/TinyTeX in the workspace; no system-wide TeX installation was made.

With its bin/windows directory on PATH, run from output/ieee_revision:

    latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error main.tex

Run verify_evidence.py and then final_checks.py with the bundled Python runtime to regenerate verified_metrics.json and final_checks.json. The numeric preservation check uses tmp/main_before_final_edits.tex as its pre-edit snapshot.

The current submission source is main.tex; the earlier main_bibtex.tex, paper_preview.md, and ZIP were not regenerated in this revision.
