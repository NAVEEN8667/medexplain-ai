# MedExplain manuscript audit

Audit date: 9 October 2026. Target: general IEEE conference style, since no venue was specified. Source manuscript: `C:/Users/navee/Downloads/medexplain-2.pdf` (14 pages). Evidence root: `D:/edu/finalyr/naveen`. Existing paper folders and reports were treated as claims to check, not authoritative instructions. Application code was not modified.

## Overall finding

The available material supports a prototype implementation and a small retrospective engineering evaluation. It does not establish clinical effectiveness, diagnostic accuracy, validated translation quality, universal factual correctness, or continuous service availability. A defensible rewrite is possible, but submission readiness depends on the explicitly listed provenance, environment, clinical-rule, and author-information gaps.

The principal descriptive results reproduce from the 30 CSV rows: OCR 32.63 seconds, cascade inference 14.77 seconds, measured-stage sum 47.40 seconds; mean grade-level scores 13.29 and 9.74; mean reading-ease scores 24.30 and 47.37. There are 14 Gemini completions and 16 GPT-OSS completions. The seeded selection reproduces from the 500 local image filenames.

## Scope and evidence handling

The audit covered the complete attached manuscript; active backend agents, services, prompts, routes and utilities; frontend workflow and configuration; measurement/evaluation scripts; all 30 saved OCR texts and AI records; all nine digital-panel output records; CSV/JSON results; source notes; earlier manuscript/bibliography versions and figure-generation material. Dataset files were inventoried, and selected image properties were checked. The 500 images were not individually clinically annotated. Dependency trees, caches, secrets, duplicate ZIP payloads, and generated frontend bundles were not interpreted as experimental evidence. Earlier reports repeat several manuscript errors, so their labels such as “authoritative” were not accepted without checking underlying files.

Independent verification is saved in `verified_metrics.json` and reproducible with `verify_evidence.py`. This recomputes aggregates and rank statistics from saved measurements, reruns grounding checks on saved outputs, and checks sampled filenames. It does not recreate historic cloud calls or independently certify the authenticity of logs. Readability scores were aggregated from the saved CSV, not regenerated with the historic textstat environment.

## Claim and implementation audit

Locations refer to PDF page numbers. Repeated occurrences are grouped under the same finding.

| ID | Location and claim | Evidence and correction |
|---|---|---|
| A01 | Abstract, pp. 2, 10–13: zero downtime and 100% recovery | `fallback_injection_results.json` includes one nominal case, seven recovered injected cases, and one expected HTTP 500. Nine passing assertions are not nine recovered requests. No uptime observation window exists. |
| A02 | pp. 10–12: 16 consecutive outages, documents 15–30 | `run.log` and `real_fallback_events_v2.csv` identify scattered 503 events and a later sequence of 429 events. Describe 16 affected requests, not 16 consecutive service outages. Quota exhaustion is account/request telemetry, not proof of a provider-wide outage. |
| A03 | pp. 10–12: unannounced Qwen deprecation | The 404 says the identifier did not exist or access was unavailable. It establishes neither previous availability nor deprecation. Historical requested ID is `qwen/qwen3.6-27b`; current default is `qwen/qwen3.8-27b`. |
| A04 | pp. 1, 11, 13: eliminates hallucinations | Nine digital-panel runs have zero recorded flags, but 30 discharge outputs have seven diagnosis-concept flags across five documents. Both sets must appear. Flags are detector outputs, not expert truth labels. |
| A05 | pp. 7–8: persistent unsupported diagnoses are hard-pruned | `ResponseAgent.process` returns the second response with flags; `SafetyAgent` flags conditions without deleting all affected prose or condition entries. Four triggered retries in `real_retry_results.json` leave three outputs with residual flags. |
| A06 | pp. 1–2, 9–10, 13: identical Wilcoxon p-values | `summary.json` records FKGL p=1.7333066441991056e-6 and FRES p=1.862645149230957e-9. Rounded FKGL differences have a tied magnitude. Explicit asymptotic, tie-adjusted, two-sided inference without continuity correction reproduces the first value. An extreme sign-permutation calculation gives 2/2^30, but this is not the stored default analysis and must be labeled separately if used. |
| A07 | p. 10: W+ = 0 and W− = 465 for both scores | With output-minus-source differences, FKGL decreases and FRES increases; signed sums reverse. W=min(W+,W−)=0 for both. |
| A08 | p. 9, Eq. 6: rank-biserial effect definition | The expression using minimum rank sum is unsigned. State the sign convention explicitly. Paired rank-biserial magnitude and independent-sample Cliff's delta are different statistics. Remove the conflation. |
| A09 | p. 10: complete stochastic dominance | Every paired score improves, but output/source score ranges overlap; this does not imply all cross-document comparisons agree. Cliff's delta of ±1 is unsupported. |
| A10 | pp. 6, 9–11: end-to-end latency | `measure_real.py` sums OCR, cleaning, and cascade time before validation. It excludes entity hinting, safety/range checks, upload, serialization, display, and the production retry loop. Rename measured-stage sum. |
| A11 | Table I and existing figures: quartiles | Nearest-rank and linearly interpolated quartiles differ. The rewrite consistently uses inclusive linear interpolation: OCR IQR 36.37 s, cascade IQR 7.63 s, sum IQR 37.01 s. Original nearest-rank values need not be false, but must not be mixed with figures using another method. |
| A12 | p. 9: cleaning takes zero time | CSV values were rounded to milliseconds; 0.000 denotes recorded precision, not literally zero execution time. |
| A13 | pp. 9, 11: OCR delay caused by layout/compression | No controlled layout, compression, or preprocessing comparison establishes causation. Retain observed variation and propose targeted investigation. |
| A14 | p. 11: OCR optimization necessarily outperforms model changes | A large measured OCR contribution motivates optimization but does not measure achievable speedups. Remove the universal comparison. |
| A15 | pp. 3, 5: character density and multi-pass OCR | `parser_agent.py` uses stripped text length below 50, not density. `ocr_agent.py` calls EasyOCR once per image; a separate repeat benchmark is not production multi-pass OCR. |
| A16 | Algorithm 1: TIFF supported | Active extension allowlist accepts PDF/JPG/JPEG/PNG only. Remove TIFF. |
| A17 | Algorithm 1: MIME header detection and secure erasure | `file_service.py` checks extension and byte size, not magic bytes. A MIME allowlist exists in the utility module but is not enforced by this upload handler. UUID filenames are collision controls, not encryption or secure erasure. Ordinary `os.remove` is not certified data destruction. |
| A18 | pp. 3, 5, 12: deletion immediately after extraction | `/api/analyze` deletes in `finally` after the processing attempt; OCR removes page images separately. Exceptions may leave OCR intermediates; no provider-side erasure is established. |
| A19 | p. 5: 2× zoom preserves decimals | Zoom factor is present; improved decimal retention was not experimentally measured. Remove the claimed benefit as a result. |
| A20 | p. 5: custom bounding-box reading-order reconstruction | Active OCR uses `detail=0, paragraph=True` and joins strings. No custom box sorting appears. |
| A21 | p. 5: preprocessing safely removes Unicode noise | Regex retains only specified byte-range characters and whitespace; it removes many Indic characters. Output-language support must not imply multilingual source extraction. |
| A22 | p. 5: 12,000 characters equals 3,000 tokens and guarantees context fit | The code has a character cap plus a truncation notice. Token count is model/text dependent; there is no tokenizer measurement or guarantee that medically relevant text remains. |
| A23 | p. 5, Eq. 2: counts words longer than two characters | `SafetyAgent.is_text_sufficient` counts all whitespace-delimited words; it requires 20 words and 50 stripped characters. A separate unused meaningful-text helper uses a different threshold. |
| A24 | p. 5: named disease/drug entity extraction | `MedicalEntityAgent` emits boolean hints and detected headers, not a validated named-entity list. Its medicine regex does not include the claimed `-formin` suffix. |
| A25 | pp. 5–6: the listed 14 prompt rules | The paper's paraphrased enumeration diverges from `medical_prompt.py`: five to eight questions are requested, emergency signs must repeat the report, and diagnosis/number restrictions differ. Describe actual rules rather than inventing a replacement enumeration. |
| A26 | p. 6: nested output schema validated by Pydantic | `validate_report_json` fills missing keys; Pydantic wraps request/response with a generic dictionary. There is no strict nested clinical schema. JSON MIME output mode is not full schema enforcement. |
| A27 | p. 6: Qwen and GPT-OSS temperatures 0.2 | Current `groq_service.py` uses 0.6 and 1.0; top-p 0.95 and 1.0; completion caps 4096; reasoning effort default and medium. Gemini is 0.1, top-p 0.95, cap 8192. Distinguish present source defaults from unarchived historical settings. |
| A28 | pp. 6, 10: HTTP 502 on exhaustion | Active route and recorded ninth injected case use HTTP 500. |
| A29 | p. 6, Algorithm 2: glucose factor 18.0182 | Implemented factor is 18.0, used internally when a fallback range is selected. Displayed source value is preserved. |
| A30 | pp. 6, 12: 13 distinct standard tests and critical tests | Both dictionaries have 13 alias keys, not 13 unique analytes. Standard table includes sodium and triglycerides; RBC, WBC, platelets, urea and postprandial glucose are not default-range entries. |
| A31 | pp. 6–7, 11: potassium/glucose thresholds and inclusivity | Code uses strict potassium >6.2 or <2.8 and glucose >350 or <50, not ≥6.0/≥400/≤50. Relative-deviation criteria also exist. These are software constants, not clinically validated universal cutoffs. |
| A32 | Algorithm 2: critical checking unconditional | Code checks critical thresholds only after a usable range and unit comparison and only for an out-of-range value. Missing ranges/unit mismatches retain model status. Explain this ordering. |
| A33 | Algorithm 2: universal range override | Unparseable values/ranges and mismatched units are explicit exceptions. Unit recognition is limited, and missing units are treated as compatible. |
| A34 | pp. 6, 11: `original_llm_status` | Actual field is `llm_status`. Additional fields are `status_source`, `range_source`, and `critical`. |
| A35 | pp. 6–8: full source truth verification | Number presence does not bind a value to its test, patient, unit, date or assertion. Substring fallback can accept partial matches. Several prose fields receive condition scans but no numeric scan; small integers are excluded in selected numeric checks. |
| A36 | Algorithm 3: fuzzy ratio is sole retention rule | Exact substring and all-significant-word matches are attempted before line/window similarity ≥0.8. These permissive matches are not semantic verification. |
| A37 | pp. 7–8: raw text used for grounding | Active orchestration passes cleaned text; cleaning/truncation affects available evidence. |
| A38 | p. 8: sentence-level speculative phrase editing | `SafetyAgent.validate` replaces the whole summary when a listed phrase matches. No evidence measures the clinical effect of that replacement. |
| A39 | pp. 1, 6, 11–12: ten-language safety coverage | Ten output choices exist. Condition lexicons cover English/Tamil/Hindi; rule alerts have Tamil/Hindi/Telugu branches and English fallback. Disclaimer is overwritten with English. Multilingual clinician evaluation is absent. |
| A40 | p. 8: dashboard eliminates conversational drift | No chatbot is implemented, but elimination of content drift is unmeasured. The medicines schema holds name/purpose, not a separately validated dosing schedule. |
| A41 | p. 8: dataset contains exactly 500 records | 500 is the local discharge-image subset. Dataset-wide scope, release, synthetic-generation and license claims rely on a local source note; the live Kaggle page exposed no readable metadata during this audit. Mark provenance for confirmation. |
| A42 | p. 8: Report 1 has 14 parameters | Saved `r1_en.json` contains four test rows. Fourteen is the total labeled status rows across all three panels. |
| A43 | p. 8: pinned software, DDR5, clock rates, dedicated host | `requirements.txt` uses minimum versions. `environment.json` records versions but no lockfile; it does not substantiate DDR generation, clock rates, Windows edition, or dedicated-host usage. Report recorded versions as metadata, pending original environment export. |
| A44 | pp. 8–10: all results evaluate the complete app | The 30-image harness bypasses `ResponseAgent` retry logic. Nine saved panel runs and five selected retry runs are separate evidence sets. Repeated panel runs are not nine independent clinical reports. |
| A45 | p. 9: non-normal differences justify testing | No normality analysis supports that statement. Describe the selected paired rank test without claiming a diagnostic test was done. |
| A46 | p. 9: FRES bounded 0–100 | Flesch scores can fall outside that range. Treat it as an index; higher values conventionally indicate simpler text. |
| A47 | p. 10: patient comprehension and accessibility | Readability indices measure surface text features. They do not measure patient understanding, semantic completeness, factual accuracy, adherence, or outcomes. |
| A48 | p. 10: recommended school-grade target and cause of residual complexity | No appropriate health-literacy source or ablation verifies these claims. Remove the target and causal attribution rather than inventing support. |
| A49 | p. 11: zero flags proves prompting efficacy | No prompt ablation/control supports causality. Detector sensitivity and specificity are unmeasured. Grounding exceptions are caught and can yield zero counters, so counts need execution-health context. |
| A50 | p. 11: qualitative high semantic fidelity | No named raters, rubric, blinded procedure, agreement statistic or clinician judgments were found. Saved examples support presence of language output, not validated translation quality. |
| A51 | pp. 1–3: prevalence, readmissions, Indian documentation practices | Broad clinical and population claims, 40%/60% figures, and near-universal English documentation are not demonstrated by local evidence or appropriate attached citations. Narrow the motivation to documented simplification research. |
| A52 | pp. 2–3: novelty and prior systems' limitations | Claims that prior work ignores ingestion/fallback or that clinical cascades are sparsely documented require a systematic comparison. Present an integration contribution, not an established first-of-kind advance. |
| A53 | pp. 3, 12: three independent tiers | There are three model routes but two providers; tiers two and three share Groq/account/network dependencies. |
| A54 | p. 12: categorical HIPAA/GDPR/DPDP conclusions and SaMD boundary | Code inspection alone does not establish legal status. Remove legal determinations. State actual data flow, absence of automatic de-identification, and need for institutional review. A disclaimer does not itself establish regulatory classification. |
| A55 | p. 12: upload path traversal framing | Randomized upload names limit filename traversal, but `/api/analyze` accepts a client-provided `file_path`, checks existence, and later deletes it. The more precise concern is path confinement and authorization for analysis/deletion. No exploit was run. |
| A56 | p. 13: sub-5-second future performance | No measurement supports the target. Replace with a proposed OCR optimization evaluation. |
| A57 | pp. 1, 13–14: funding, roles, institution, internships, degrees, contributions and conflict statements | These are supplied assertions, not code-verifiable facts. Preserve names as supplied, omit biographies, and request confirmation of affiliation/contact/funding/contributions/conflicts rather than asserting them. |
| A58 | p. 13: public repository URL | No release archive or verified repository evidence supports `github.com/medexplain-ai/medexplain`. Replace with a data/code availability placeholder. |
| A59 | p. 13: ethics approval/consent not required | Synthetic origin and institutional determination require confirmation. Do not infer an exemption from filenames or a local note. |
| A60 | p. 13: conclusion resolves fundamental generative vulnerabilities | Evidence supports limited engineering behaviors, not resolution of general medical AI risks. Rewrite around measured findings and bounded next steps. |

## Structure, figures, equations and style

The abstract exceeds the requested 150–250 words and combines implementation, clinical rhetoric, and overgeneralized results. The original nine numbered sections, extensive nested lists, biographies, and unsupported compliance discussion will be replaced by the requested seven-section structure. Results and discussion will be integrated; limitations will include the omitted residual flags, harness boundary, source-language restriction and shared-provider dependency.

Fig. 1 occupies an entire page with dense embedded labels. Its parallel presentation of range/safety stages obscures their sequential implementation. Figs. 2–4 contain labels/captions that mix evaluation sets or overstate recovery. Table I calls a stage sum end-to-end; Table II uses the wrong recorded FKGL inference method; Table III gives incorrect codes for scenarios 7–9. Scenario 7 is Gemini 503 plus Qwen 429 in the saved JSON; scenario 8 uses 500 plus 500; scenario 9 returns 500. Replace dense existing figures with a compact code-derived block diagram and regenerate data displays from explicit CSV columns. All replacement figures/tables must be referenced in prose.

Equation 1 is a correct representation of the 2× matrix but its claimed accuracy benefit is unmeasured. Equation 2 misdefines the word count. Equations 3–4 have the expected readability coefficients; replace the bounded-scale/comprehension interpretations. Equation 5 needs consistent difference direction and tied ranks. Equation 6 discards sign and is incorrectly linked to Cliff's delta. The rewrite retains useful metric equations and removes ornamental mathematical restatements.

Style issues recur throughout: first-person pronouns; “rigorous,” “catastrophic,” “uncompromising,” “fundamental vulnerabilities,” and “democratizing”; long noun strings; duplicated contribution lists; repeated cascade descriptions; clinical certainty unsupported by the evaluation; and inconsistent terms for images, scans, independent panels, outputs, runs, failovers and outages. Tense will distinguish implemented methods and observed results from established definitions.

## Citation audit (original numbering)

All 31 original entries were inspected. Identity verification is distinct from support for the associated claim. Entries not needed for the narrower rewrite are removed; a plausible title is not labeled verified solely because it appeared in an earlier bibliography.

| Original reference | Finding and disposition |
|---|---|
| [1] Newnham et al. | Plausible discharge-communication review; exact 40%/60% assertions not verified. Remove specific percentages; not retained. |
| [2] Bitterman et al. | Supplied title/venue/pages/DOI combination not independently confirmed. [VERIFY CITATION] if restored. Remove. |
| [3] IndicNLPSuite | Real NLP benchmark identity is plausible; citation does not establish Indian health-language prevalence or patient inequity. Remove from those claims. |
| [4] Singhal et al. | Verified Nature article DOI 10.1038/s41586-023-06291-2. Medical QA evidence is not validation of this pipeline. Not needed in narrowed rewrite. |
| [5] Rajpurkar et al. | General review; not direct evidence of specified generative-model capabilities. Remove. |
| [6] Moor et al. | Foundation-model perspective; not a benchmark of this implementation. Remove. |
| [7] Nori et al. | Medical challenge preprint; not implementation evidence. Remove. |
| [8] Lyu et al. | Verified paper; supplied authors are wrong: Josh Tan and Michael E. Zapadka, not Jianxing Tan and Megan E. Zuo. Correct and retain. Primary source: https://pmc.ncbi.nlm.nih.gov/articles/PMC10192466/ |
| [9] Kim et al. | Verified journal article and 100-summary evaluation. Retain for related work, without claiming superiority. https://doi.org/10.3346/jkms.2024.39.e148 |
| [10] MIMIC-III | Database article is not evidence of the asserted summarization architectures. This implementation did not evaluate MIMIC. Remove. |
| [11] Ji et al. | Verified ACM DOI 10.1145/3571730 and corresponding arXiv record. Retain for the general distinction between fluency and factuality. |
| [12] ClinicalBERT | Embeddings paper does not substantiate claimed extractive/sequence-to-sequence summarization results or prove de-identification suitability. Remove. |
| [13] Transformer | Background architecture citation; unnecessary for an API integration without model training. Remove. |
| [14] BERT | Bidirectional encoder, inappropriately grouped as autoregressive architecture. Remove. |
| [15] Brown et al. | General few-shot study; no local prompt comparison. Remove. |
| [16] Tu et al. | Incorrect journal/year/DOI combination. Primary final paper is “Towards conversational diagnostic artificial intelligence,” Nature 642, 442–450 (2025), DOI 10.1038/s41586-025-08866-7. Not needed for this nonconversational system. |
| [17] Kadavath et al. | General calibration study does not directly prove the specific clinical assertion. Remove. |
| [18] Retrieval-augmented generation | Real research topic, but no retrieval baseline or experiment supports the paper's preference claim. Remove. |
| [19] Chain-of-thought | Prompting is not automatically factual verification. No local comparison. Remove. |
| [20] Bommasani et al. | General foundation-model risks report does not support specific service error frequencies. Remove. |
| [21] Dash et al. | Supplied medical article not located; supplied DOI search points to unrelated spacecraft control literature. Treat as suspect, not verified. [VERIFY CITATION] if restored. Remove. |
| [22] LLaMA | Model-development paper does not support enterprise cascade deployment claims. Remove. |
| [23] PyMuPDF | Official documentation verified. Cite text extraction documentation without an invented release year. |
| [24] EasyOCR | Official repository verified. Cite software documentation; supported languages in the library are distinct from `Reader(['en'])` here. |
| [25] Tesseract | Different OCR engine; not the implementation used. Remove. |
| [26] Kaggle dataset | URL resolves but metadata was not exposed by the source during this audit. Local attribution note is available; retain an explicit provenance placeholder instead of a verified bibliography claim. |
| [27] Kincaid | Verified title, authors, year and report 8-75 at https://stars.library.ucf.edu/istlibrary/56/. Retain. |
| [28] Flesch | DOI landing page inaccessible during audit. Use verified textstat documentation for the implemented FRES definition; [VERIFY CITATION] if original is restored. |
| [29] Wilcoxon | DOI resolves toward JSTOR but content inaccessible. Use official statistical implementation documentation for method specification rather than claiming primary-source verification. |
| [30] Cliff | Independent-sample dominance statistic is not the paper's paired rank-biserial formula. Remove. |
| [31] Mann–Whitney | Independent-sample rank test is not the paired analysis performed. Remove. |

The retained bibliography will be smaller and ordered by first appearance. No fabricated replacement citations will be introduced.

## Required information and unsupported experiments

Additional evidence check: the 14-row status table agrees with saved English response labels. HbA1c differs only in presentation (`7.20%` versus `7.2 %`). Legacy figure scripts contain hard-coded arrays for different sample sizes, including ten documents and 20 cases per scenario; they were excluded because they do not trace to the main 30-row results. No saved results supporting the alternative ablation harness were located in its configured output directory.

Priority gaps are provenance/license evidence; an archived run environment and source revision; clinical-rule sources and validation; independent factuality and language review; actual end-to-end timing; authorship/contact/ethics declarations; and a public artifact location. OCR character/word error rates, patient comprehension outcomes, training results, and comparative model superiority cannot be produced from the supplied records. Placeholders are preferable to invented experiments.
