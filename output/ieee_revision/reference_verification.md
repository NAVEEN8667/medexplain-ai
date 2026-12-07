# Reference verification for the final revision

Checked 9 October 2026. The manuscript contains 22 IEEE-style references.
The count includes research articles, standards, software documentation, and
the dataset record. It does not mean that every item is an IEEE publication.

| Key | Verification source | Role in the manuscript |
| --- | --- | --- |
| lyu2023 | https://doi.org/10.1186/s42492-023-00136-5 | Radiology-report simplification; publisher metadata and abstract checked. |
| kim2024 | https://www.jkms.kr/pdf/10.3346/jkms.2024.39.e148 | Korean discharge summaries; publisher title, authors, year, volume, issue, and article number checked. |
| ji2023 | https://doi.org/10.1145/3571730 | Hallucination survey; ACM metadata checked. |
| ahrq2024 | https://psnet.ahrq.gov/issue/ahrq-health-literacy-universal-precautions-toolkit-2nd-edition | Official page identifies the third edition, Cindy Brach as editor, and March 2024 publication despite its legacy URL. |
| smith2007 | https://research.google/pubs/an-overview-of-the-tesseract-ocr-engine/ | Author's institutional record confirms title, venue, year, and pages; IEEE record confirms DOI. |
| hom2022 | https://pubmed.ncbi.nlm.nih.gov/35608136/ | Research article abstract and bibliographic metadata checked. Publisher DOI endpoint did not load during this session. |
| layoutlmv2 | https://aclanthology.org/2021.acl-long.201/ | Publisher metadata, abstract, pages, and DOI checked. |
| pymupdf | https://pymupdf.readthedocs.io/en/latest/recipes-text.html | Official text-extraction documentation. |
| easyocr | https://github.com/JaidedAI/EasyOCR | Official software repository. |
| clinicalbert | https://aclanthology.org/W19-1909/ | Publisher metadata and abstract checked; first-author-plus-et-al. form avoids discrepancies in secondary author-name displays. |
| singhal2023 | https://doi.org/10.1038/s41586-023-06291-2 | Nature article; volume 620, pages 172--180, year 2023 confirmed. |
| decideai | https://www.nature.com/articles/s41591-022-01772-9 | Corrected publisher record, scope, year, volume, pages, and DOI checked. Cited for future clinical evaluation, not as a claim that this offline study is a live clinical trial. |
| selfcheckgpt | https://aclanthology.org/2023.emnlp-main.557/ | Publisher metadata, abstract, pages, and DOI checked. |
| factscore | https://aclanthology.org/2023.emnlp-main.741/ | Publisher metadata, abstract, pages, and DOI checked. |
| frugalgpt | https://arxiv.org/abs/2305.05176 | Primary author-deposited preprint; explicitly cited as arXiv, not assigned an invented journal or proceedings venue. |
| routellm | https://arxiv.org/abs/2406.18665 | Primary author-deposited preprint, first submitted in 2024; explicitly cited as arXiv. |
| clsi2010 | https://clsi.org/shop/standards/ep28/ | Official third-edition EP28-A3c record, published October 2010. Supports interval-verification methodology, not the coded alert constants. |
| medlineglucose | https://medlineplus.gov/ency/article/003482.htm | Official NLM resource states a normal fasting interval of 70--99 mg/dL. |
| patel2026 | https://api.datacite.org/dois/10.34740/KAGGLE/DSV/16402426 | Official DOI-registry response confirms the title, Devkumar Patel, Kaggle, 2026, DOI, and version URL. License and synthetic provenance are from the Kaggle metadata supplied by the user; the registry has no rights entry. |
| kincaid1975 | https://stars.library.ucf.edu/istlibrary/56/ | Institutional repository record. |
| textstat | https://github.com/textstat/textstat | Official software documentation. |
| scipy | https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wilcoxon.html | Official Wilcoxon documentation. Historical runtime versions remain transcribed metadata. |

## Clinical constant match

The three aliases fasting glucose, fasting blood sugar, and fbs in
code/backend/services/range_validator.py share the stored bounds
(70.0, 99.0, "mg/dl"). Those bounds match the MedlinePlus fasting-glucose
description. This is a retrospective numeric match, not evidence that
Antigravity originally used that source.

No claim is made that MedlinePlus validates the critical thresholds, the
1.5/0.6 relative-deviation rules, or the other fallback ranges. Their
implementation-derived status is stated in Section VI.

## AI tools

The user confirmed Antigravity and Codex/GPT Astra and replied "NONE" when
asked about additional tools. The acknowledgment uses those names and
does not add ChatGPT as a separate tool.
