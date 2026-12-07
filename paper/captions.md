# MedExplain AI - All Figure Captions

This document lists the captions for every figure generated in the project, divided by final manuscript figures and legacy evaluation figures.

---

## Part 1: Final Manuscript Figures

Use these captions when uploading the final manuscript figures to your LaTeX editor or submission portal.

**Figure A (Architecture / `figures/final/FigA_Architecture.png`):** 
System Architecture and Resilient Inference Cascade of MedExplain AI, illustrating the flow from document ingestion through the format-adaptive text extraction, multi-tier LLM cascade, rule-based range validation, safety grounding, and final UI presentation.

**Figure 4 (Latency / `figures/final/Fig4_Latency.png`):** 
Processing Latency. (a) Repeated EasyOCR extraction duration strip plot. (b) End-to-end stage latency boxplots comparing OCR extraction overhead against Tier 1 and Tier 3 LLM inference.

**Figure 5 (Fallback / `figures/final/Fig5_Fallback_Evidence.png`):** 
Multi-Tier Fallback Evidence. Top: Synthetic fault injection pass/fail rates. Bottom: Chronological stem plot of 16 real-world Tier 1 API failures (HTTP 503 and 429), all successfully recovered by the fallback cascade.

**Figure 6 (Readability / `figures/final/Fig6_Readability.png`):** 
Readability Analysis. Paired trajectories demonstrating universal improvement across 30 document samples for both Flesch-Kincaid Grade Level (lower is better) and Flesch Reading Ease Score (higher is better).

---

## Part 2: Legacy & Evaluation Figures

These are the captions for the older evaluation figures that were generated using early testing scripts.

**Legacy Figure 4 (Latency / `figures/Fig4_Processing_Latency.png`):**
A stacked bar chart of EasyOCR extraction time vs. Tier-1 Gemini inference time for 10 document samples.

**Legacy Figure 5 (Fallback / `Fig5_Controlled_MultiTier_Fallback_Evaluation.png`):**
A bar chart displaying the fallback success rates across 4 controlled tiers (Normal, Gemini Failure, Gemini+Qwen Failure, All Tiers Failure).

**Legacy Figure 6 (Readability / `figures/Fig6_Readability_Comparison.png`):**
A two-panel side-by-side bar chart comparing FKGL and FRES readability scores for original OCR text vs AI-generated text for 10 document samples.
