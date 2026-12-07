# MedExplain AI: Medical Report Explanation with Rule-Based Checks and Model Fallback

Logeshwar K S, Manikandan R, MohanKumar V, Naveenkumar T M, and Swathi K

**[DATA NEEDED: confirmed affiliation and corresponding contact]**

**Abstract—**Medical report explanation requires accessible language while preserving the details of the source document. MedExplain AI combines text extraction, cloud-based generation, laboratory range checks, and lexical grounding checks in a web application. Digital Portable Document Format files are parsed directly, whereas document images are processed with optical character recognition. A sequential model cascade provides alternative generation routes when a request encounters a service or parsing error. The interface offers ten output-language choices; quantitative readability evaluation was restricted to English. Saved measurements from 30 discharge-summary images showed mean extraction and cascade times of 32.63 and 14.77 seconds, respectively. Their measured-stage sum averaged 47.40 seconds and excluded post-generation validation and user-interface operations. Mean Flesch--Kincaid Grade Level decreased from 13.29 to 9.74, and mean Flesch Reading Ease increased from 24.30 to 47.37. All recorded requests completed, including 16 routed to the final model tier. Automated grounding counters identified seven unsupported-condition flags in five discharge outputs, while nine runs on three digital laboratory panels recorded none. These observations support further evaluation of the integrated workflow. Independent factuality review, language-specific assessment, and patient-comprehension testing remain necessary to establish its suitability for patient-facing use.


**Index Terms—**

medical report explanation, optical character recognition, large language models, readability, rule-based validation, model fallback



## I. Introduction

Medical reports contain terminology and numerical results intended for clinical interpretation. Rewriting that material in everyday language is a distinct task: an explanation should remain traceable to the report while making its content easier to read. Research on radiology-report translation and patient-friendly discharge summaries has demonstrated the feasibility of language-model assistance, alongside the need to evaluate the resulting content [1], [2]. Fluent generation alone does not establish factual consistency [3].

An implemented explanation service also needs to handle the document supplied by a user. A digital text layer, a scanned page, and a standalone image require different extraction paths. Cloud requests introduce another operational dependency, and generated test-status labels require scrutiny independently of the surrounding prose. These concerns motivate an integrated workflow with inspectable processing stages.

This paper presents MedExplain AI, a prototype that combines document extraction, structured generation, deterministic laboratory checks, lexical grounding checks, and sequential model fallback. The contribution is the integration and evidence-based characterization of these components. The evaluation reports saved timing and English readability measurements, separates live request outcomes from mocked routing tests, and examines both detected grounding issues and selected label corrections. It does not establish a new model architecture or comparative clinical superiority. Section II discusses related work. Section III describes the implementation, Section IV defines the evaluation, and Section V reports results. Section VI identifies limitations and future work, followed by the conclusion in Section VII.


## II. Related Work


### A. Report Simplification

Lyu et al. studied the translation of radiology reports using ChatGPT and GPT-4, including the effect of prompt design and expert assessment of translated content [1]. Kim et al. evaluated a Korean discharge-summary generation system and compared prompting strategies using professional ratings [2]. These studies motivate report-specific evaluation. Their populations, inputs, models, and assessment procedures differ from the present saved-record analysis; numerical cross-study rankings would therefore be inappropriate.


### B. Grounding and Document Processing

Research on hallucination distinguishes plausible language from content supported by an input or an external source [3]. MedExplain AI implements a narrower operational check: it compares selected output elements with extracted report text. These checks are lexical and numeric rather than a complete assessment of medical meaning. PyMuPDF provides direct document text extraction [4], and EasyOCR provides image-based recognition [5]. Combining those tools with generation addresses input handling, but extraction accuracy still requires separate measurement.


### C. Evaluation Gap

Text readability, factual consistency, and service completion answer different questions. An explanation can have shorter sentences while omitting relevant information; a completed request can still contain a flagged statement. The present evaluation keeps these outcomes separate. Its focus is an auditable account of an implemented workflow, with saved inputs, outputs, and measurements linked to each reported result.


## III. Methodology


### A. Extraction and Input Preparation

The backend was implemented with FastAPI and the interface with React. Portable Document Format (PDF) files and images with `.jpg`, `.jpeg`, or `.png` extensions were accepted. The default upload limit was 20× 1024^2 bytes. For a PDF input, PyMuPDF extracted the text layer. Fewer than 50 stripped characters, or an empty extraction, selected the scanned-document path. That path rendered each page at a scale factor of 2.0 before EasyOCR processing. Standalone images entered EasyOCR directly. The configured reader used English recognition on the central processing unit (CPU).

Cleaning normalized spacing, removed selected characters and page-label patterns, and retained at most 12,000 source characters before appending a truncation notice. The accepted character range excludes many Indic characters, so the implemented output-language choices should not be interpreted as equivalent source-language coverage. An input-sufficiency check required at least 50 stripped characters and 20 whitespace-delimited words. Pattern matching then supplied hints about laboratory values, medication content, assessment headings, and document sections. These hints were metadata rather than a validated list of extracted clinical entities.


### B. Generation and Fallback

The prompt specified source-based explanations, preservation of values and units, restrictions on unsupported diagnoses, and two examples. It requested JavaScript Object Notation (JSON) with nine top-level fields: summary, medical terms, test results, medicines, recommendations, doctor questions, emergency signs, mentioned conditions, and a disclaimer. Missing keys were populated with defaults. This procedure provided basic structure normalization rather than complete validation of nested clinical content.

The configured large language model (LLM) cascade attempted Gemini first, followed by a Groq analysis route and a Groq reasoning route. Exceptions and unparseable responses advanced the request to the next route. Exhaustion of all routes produced Hypertext Transfer Protocol (HTTP) status 500. The last two routes shared a provider and therefore did not provide independent provider redundancy. Table I records current source defaults; these are distinguished from the historical run configuration.

TABLE I. Current Generation Defaults in the Inspected Source

| Setting | Gemini | Groq analysis | Groq reasoning |
|---|---:|---:|---:|
| Temperature | 0.1 | 0.6 | 1.0 |
| Top-p | 0.95 | 0.95 | 1.0 |
| Output token cap | 8192 | 4096 | 4096 |

Model identifiers: `gemini-2.5-flash`; `qwen/qwen3.8-27b`; `openai/gpt-oss-120b`. Groq reasoning settings were default and medium, respectively. The analysis identifier was environment-overridable.


### C. Range and Grounding Checks

Range validation normalized Indic digits and parsed numerical values and reference intervals. A usable supplied interval took precedence over a built-in range. The standard-range dictionary and critical-threshold dictionary each contained 13 alias keys, including multiple names for the same analyte. When a glucose fallback range required conversion, the implementation used a factor of 18.0 internally and retained the displayed source value.

For an applicable interval, in-range values received the label Normal. Out-of-range values received Mildly Abnormal or Seriously Abnormal according to coded thresholds and relative deviation rules. The latter included values at least 1.5 times a positive upper bound or at most 0.6 times a positive lower bound. Critical checks were reached only after a usable interval and unit comparison. Missing ranges, unparseable values, and recognized unit mismatches could retain the model label. The original label was stored as `llm_status`; provenance fields distinguished rule and model assignments. These rules describe software behavior and are not presented as universal clinical standards. **[DATA NEEDED: clinical sources and validation for range and alert rules]**.

Grounding checks compared selected output numbers with numbers in the cleaned report. Test names were retained after an exact substring match, a significant-word match, or a sequence similarity of at least 0.8 against a line or word window. Unmatched test rows were removed. Condition checks used English source terms and English, Tamil, and Hindi output lexicons. A condition flag on the initial response triggered at most one additional generation in the production orchestrator. Flags could remain after that retry. Numeric presence checks did not establish correct association between a value and a particular test.

```text
PDF extraction or English image recognition
                    ↓
Cleaning → Sufficiency check → Context hints
                    ↓
Gemini → Groq analysis → Groq reasoning
       (advance on service/parsing error)
                    ↓
JSON defaults → Range checks → Grounding
                    ↓
Initial condition flag: regenerate once and repeat checks
                    ↓
Return current output, flags, and retry count
```

Fig. 1. Production processing order. The saved image-measurement harness applied validation once and did not execute the orchestrator's retry loop.


### D. Processing Algorithm and Presentation

Fig. 1 summarizes the component order. Algorithm 1 states the production sequence.

Algorithm 1: Report explanation

1. Extract document text through the applicable PDF or image path.
1. Clean the extracted text, check sufficiency, and construct context hints.
1. Request structured generation through the sequential model cascade.
1. Populate missing fields, apply range rules, and compute grounding flags.
1. If the initial response has a condition flag, regenerate once with a targeted instruction and repeat the checks.
1. Return the current response, flags, and retry count; request local-file cleanup after processing.


The interface offered English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, and Punjabi. It displayed a summary, laboratory table, glossary, medicine information, recommendations, questions, alerts, and a disclaimer, with browser printing available. English text replaced the generated disclaimer during validation. Rule-generated alerts had dedicated Tamil, Hindi, and Telugu wording, with English used otherwise. Language selection therefore described generation options rather than complete localization of every component.


## IV. Experimental Setup


### A. Evidence Sets

The local dataset directory contained 500 discharge-summary images. A deterministic sample of 30 filenames was selected from the sorted list using a random seed of 42. The saved sample list matched a repeated selection from those filenames. The local source note attributed the collection to the Kaggle dataset Noisy Medical Document Images (OCR) and described it as synthetic. This provenance remains conditional: **[DATA NEEDED: dataset release record, license, synthetic-data documentation, and acquisition evidence]**.

The main measurement set contained one saved OCR text, one generated response, and one timing/readability row per selected image. Separate functional evidence comprised nine saved runs on three digital panels: one English hematology run; three English renal/metabolic runs; and five lipid-panel runs, comprising one English, one Hindi, and three Tamil outputs. These were repeated executions of three documents rather than nine independent clinical samples. A labeled table contained 14 test rows across the panels. Its labels supported an internal binary agreement check; independent clinical adjudication was not documented.

Two additional records were examined separately. A mocked routing suite contained nine scenarios, including nominal execution and total route exhaustion. A selected retry set contained five previously flagged discharge documents. Its selection precluded interpreting the outcomes as a population-level retry rate.


### B. Environment and Reproducibility

The saved environment record listed Windows 11, an Intel Core i5-13420H processor, 8 physical cores, 12 logical threads, and approximately 15.7 gibibytes (GiB) of memory. It recorded CPU-only OCR, Python 3.14.7, EasyOCR 1.7.2, PyTorch 2.14.0, PyMuPDF 1.28.2, FastAPI 0.141.1, google-genai 2.25.0, groq 1.7.0, textstat 0.7.13, and SciPy 1.18.1. These values are transcribed metadata, not a reconstructed historical installation. The dependency file specified minimum versions. **[DATA NEEDED: original environment export and source revision for each measurement run]**.

Generation used pretrained services; no model training or fine-tuning was performed by the measurement harness. Consequently, training epochs, optimizer settings, and training/test splits do not apply to these results. Historical request errors named `qwen/qwen3.6-27b`, whereas the inspected source default used the identifier in Table I. **[DATA NEEDED: archived historical prompt, model configuration, and run timestamps with timezone]**.


### C. Timing, Readability, and Agreement Metrics

The timing harness recorded OCR, cleaning, and complete cascade-call duration. Its reported sum was

T_sum = T_OCR + T_clean + T_cascade. (1)

Equation (1) excludes post-generation validation, upload, display, and production retries. The first image could include lazy reader initialization. Cleaning values were stored to millisecond precision. Means, sample standard deviations, medians, and interquartile ranges were recomputed from the saved rows; quartiles used linear interpolation.

Flesch--Kincaid Grade Level (FKGL) was defined using the established coefficients [6]:

FKGL = 0.39(W/S) + 11.8(Y/W) − 15.59. (2)

Here, W, S, and Y denote word, sentence, and syllable counts. Flesch Reading Ease (FRES), as implemented by textstat [7], was

FRES = 206.835 − 1.015(W/S) − 84.6(Y/W). (3)

Lower FKGL and higher FRES indicate simpler surface text under these formulas. Equations (2) and (3) do not measure clinical understanding.

The baseline comprised raw English OCR text. Generated text combined the summary, glossary explanations, medicine purposes, recommendations, and doctor questions; it excluded other response fields. Aggregation therefore compared different textual selections, with OCR noise present in the baseline. Saved document scores were used without regenerating cloud responses or rerunning the historical textstat installation.

Paired differences were defined as output minus source. Two-sided Wilcoxon statistics used average ranks for tied magnitudes, following the documented distinction between exact and asymptotic calculations [8]. FKGL used a tie-adjusted normal approximation without continuity correction; FRES used the exact untied distribution. Differences were rounded to the recorded score precision before tie inspection. Binary status agreement collapsed both abnormal labels into Abnormal and compared stored labels with the supplied expected labels. It was not a three-class severity evaluation.


## V. Results and Discussion


### A. Recorded Timing

All 30 CSV rows contained completed outputs and empty error fields. Table II gives the stage measurements. OCR accounted for approximately 68.8% of the aggregate measured-stage time. This identifies extraction as a substantial measured cost, but the data do not isolate the effects of layout, initialization, document density, or competing CPU activity. A dedicated optimization experiment is needed before estimating an achievable reduction.

TABLE II. Saved Stage Timings in Seconds Across 30 Images

| Stage | Mean ± SD | Median | IQR |
|---|---:|---:|---:|
| OCR | 32.63 ± 18.51 | 18.42 | 36.37 |
| Cleaning | 0.000 ± 0.000 | 0.000 | 0.000 |
| Cascade | 14.77 ± 4.77 | 15.07 | 7.63 |
| Measured-stage sum | 47.40 ± 19.83 | 35.86 | 37.01 |

SD: sample standard deviation; IQR: interquartile range. Recorded cleaning zeros reflect storage precision. The sum is not user-perceived elapsed time.


### B. English Readability

Table III reports the paired score changes. All 30 FKGL differences were below zero and all 30 FRES differences were above zero. The signed-rank minimum was zero for both measures. FKGL yielded p=1.73×10^-6 with the specified approximation, and FRES yielded p=1.86×10^-9 with the exact calculation. The paired score directions were consistent, but the magnitude of a score change should not be equated with improvement in comprehension or clinical usefulness.

TABLE III. English Readability Scores: Mean and Sample SD

| Metric | OCR baseline | Output | Paired change |
|---|---:|---:|---:|
| FKGL | 13.29 ± 0.74 | 9.74 ± 0.75 | −3.55 ± 0.93 |
| FRES | 24.30 ± 4.42 | 47.37 ± 5.11 | 23.07 ± 5.77 |

The baseline is the available within-document comparator. No independently evaluated alternative simplifier, same-document model comparison, or prompt ablation was present. The observed score shift may reflect simplification, content selection, and properties of the OCR baseline. Their individual contributions remain unseparated. **[DATA NEEDED: independent baseline outputs, matched content assessment, and expert factuality ratings]**.


### C. Routing Outcomes

Gemini served 14 image requests and GPT-OSS served 16. The event record attributed seven primary-route errors to HTTP 503 and nine to HTTP 429; the intermediate route returned HTTP 404. These observations establish completion of the affected recorded requests, not provider-wide outage recovery or an uptime guarantee. The model-access error does not establish endpoint deprecation. The different documents and request conditions also preclude a controlled speed comparison between the serving models.

Table IV distinguishes assertion outcomes from returned explanations in the mocked suite. Seven injected-error cases reached another model route. The nominal case returned directly, and the all-route-error case returned the expected HTTP 500. All nine assertions passed, but only eight scenarios returned an explanation. Mock execution times were excluded from cloud-performance interpretation.

TABLE IV. Recorded Mocked Routing Outcomes

| Scenario | Outcome |
|---|---|
| Nominal response | Gemini |
| Gemini 503 | Groq analysis |
| Gemini 429 | Groq analysis |
| Gemini timeout | Groq analysis |
| Gemini invalid JSON | Groq analysis |
| Gemini 503; analysis 404 | Groq reasoning |
| Gemini 503; analysis 429 | Groq reasoning |
| Gemini 500; analysis 500 | Groq reasoning |
| All routes return errors | HTTP 500 |


### D. Grounding and Status Checks

The nine digital-panel outputs recorded zero unsupported-number, invented-test, and unsupported-condition counters, with no recorded retries. In contrast, the 30 discharge outputs contained seven condition flags across five documents. Reapplying the current grounding checker to those saved responses reproduced the seven flags. They concerned the infection concept in glossary text and require expert review to distinguish an unsupported patient assertion from a general definition. Automated counts should therefore be described as detected lexical conditions rather than confirmed hallucination prevalence.

The separate retry records contained five selected documents. One initial response had no condition flag. Four triggered a retry; one became flag-free and three retained at least one flag. These records demonstrate the retry behavior without establishing consistent removal of unsupported content.

For the 14 labeled laboratory rows, stored model labels agreed with the supplied binary labels in 12 cases, while final labels agreed in all 14. The two binary corrections concerned fasting blood sugar. Two additional changes modified severity without changing the binary category. These are small internal agreement results using supplied labels. They do not constitute diagnostic-accuracy estimates. **[DATA NEEDED: independent annotation protocol, reviewers, adjudication, and severity labels]**.


## VI. Limitations and Future Work


### A. Evaluation Coverage

The evidence comprises a small image sample, repeated digital-panel runs, mocked routing cases, and a selected retry set. Clinical representativeness remains unestablished. An expanded evaluation should include authenticated document provenance, reference transcriptions for OCR, independent factuality labels, and a document-level sampling plan. Readability analysis should compare matched content and preserve the exact scoring environment. **[DATA NEEDED: reference transcriptions, OCR error measurements, and full request timing traces]**.

Patient understanding and regional-language quality remain separate evaluation targets. Native-speaking clinical review should assess preservation of findings, numerical associations, omissions, and clarity for each intended language. Patient-comprehension assessment should use a defined protocol rather than treating a readability score as a surrogate outcome. **[DATA NEEDED: language-specific review and patient-comprehension evidence]**.


### B. Implementation Boundaries

The grounding detector uses a finite concept lexicon and permissive lexical matching. It can flag general explanatory text and overlook unsupported relationships between otherwise present words and numbers. Exceptions within the checker can be caught while zero counters are returned. Explicit validation-health indicators would distinguish an executed clean check from an interrupted check.

The range engine treats unspecified units as compatible and does not independently establish that a supplied interval was correctly extracted. Critical checks depend on prior range processing. Unexpected status strings are normalized to Normal in the safety stage, which can obscure uncertainty. An explicit unverified state, stronger unit handling, sourced clinical rules, and tests for boundary conditions would improve interpretability. Label changes should also be reconciled with explanatory prose, because changing a status field does not necessarily revise its accompanying meaning.


### C. Data Handling and Deployment

Extracted report text was sent to external generation services without automatic de-identification. Local cleanup used ordinary file deletion after processing; provider retention and complete removal of temporary intermediates were outside the evidence. The analysis endpoint accepted a client-supplied path, making path confinement and access control necessary before broader deployment. Authentication, request limits, file-content checks, isolated temporary paths, and data-flow review should be evaluated explicitly.

No clinical clearance, regulatory classification, or ethics exemption is inferred from the implementation or its disclaimer. **[DATA NEEDED: institutional ethics determination, data-use authorization, and deployment review]**. Public reproducibility also requires an accessible source and evidence release: **[DATA NEEDED: verified archival code and data availability link]**. Publication declarations remain pending: **[DATA NEEDED: confirmed funding, contributions, and competing-interest statements]**.


## VII. Conclusion

MedExplain AI integrated document extraction, structured explanation, laboratory range checks, lexical grounding checks, and sequential model routing. The saved evaluation showed lower English grade-level scores, higher reading-ease scores, and completion of requests that reached the final serving tier. It also exposed residual condition flags and important differences between production behavior and the timing harness. These findings establish a bounded engineering baseline. Further work should prioritize independently assessed factuality, language coverage, clinical-rule validation, reproducible environments, and measurement of complete user-facing processing time.

## References


[1]  Q. Lyu, J. Tan, M. E. Zapadka, J. Ponnatapura, C. Niu, K. J. Myers, G. Wang, and C. T. Whitlow, “Translating radiology reports into plain language using ChatGPT and GPT-4 with prompt learning: results, limitations, and potential,” Visual Computing for Industry, Biomedicine, and Art, vol. 6, art. 9, 2023, doi: 10.1186/s42492-023-00136-5.

[2]  H. Kim, H. M. Jin, Y. B. Jung, and S. C. You, “Patient-friendly discharge summaries in Korea based on ChatGPT: Software development and validation,” Journal of Korean Medical Science, vol. 39, no. 16, art. e148, 2024, doi: 10.3346/jkms.2024.39.e148.

[3]  Z. Ji et al., “Survey of hallucination in natural language generation,” ACM Computing Surveys, vol. 55, no. 12, pp. 1--38, 2023, doi: 10.1145/3571730.

[4]  Artifex Software, “Text,” PyMuPDF Documentation. Accessed: Oct. 9, 2026. [Online]. Available: https://pymupdf.readthedocs.io/en/latest/recipes-text.html

[5]  Jaided AI, “EasyOCR,” software repository. Accessed: Oct. 9, 2026. [Online]. Available: https://github.com/JaidedAI/EasyOCR

[6]  J. P. Kincaid, R. P. Fishburne Jr., R. L. Rogers, and B. S. Chissom, “Derivation of new readability formulas (Automated Readability Index, Fog Count and Flesch Reading Ease Formula) for navy enlisted personnel,” Research Branch Rep. 8-75, 1975. [Online]. Available: https://stars.library.ucf.edu/istlibrary/56/

[7]  Textstat contributors, “Textstat,” software documentation. Accessed: Oct. 9, 2026. [Online]. Available: https://github.com/textstat/textstat

[8]  SciPy developers, “Wilcoxon,” SciPy Documentation. Accessed: Oct. 9, 2026. [Online]. Available: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wilcoxon.html

