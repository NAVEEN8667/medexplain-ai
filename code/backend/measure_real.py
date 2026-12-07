"""
measure_real.py – Real Pipeline Measurement Harness
Samples 30 discharge summary images, executes the genuine OCR and LLM pipeline,
computes readability scores on real outputs, logs metrics, and outputs CSV + summary JSON.
"""

import os
import sys
import time
import json
import random
import asyncio
import logging
import ssl
import certifi
from pathlib import Path

# Configure SSL context for certificate verification
try:
    ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())
except Exception:
    pass

import textstat
import numpy as np
from scipy import stats
from dotenv import load_dotenv

# Ensure backend imports work
BACKEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_DIR.parent.parent
sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from agents.ocr_agent import OCRAgent
from agents.simplification_agent import SimplificationAgent
from agents.medical_entity_agent import MedicalEntityAgent
from agents.safety_agent import SafetyAgent
from services.gemini_service import GeminiService
from utils.json_utils import extract_json_from_text, validate_report_json
from services.range_validator import validate_test_results
from prompts.medical_prompt import build_analysis_prompt

# Setup output paths under testing/measured
TESTING_DIR = REPO_ROOT / "testing"
DISCHARGE_DIR = TESTING_DIR / "discharge_summaries"
MEASURED_DIR = TESTING_DIR / "measured"
OCR_DIR = MEASURED_DIR / "ocr"
AI_DIR = MEASURED_DIR / "ai"

MEASURED_DIR.mkdir(parents=True, exist_ok=True)
OCR_DIR.mkdir(parents=True, exist_ok=True)
AI_DIR.mkdir(parents=True, exist_ok=True)

# Configure logging to both console and run.log
LOG_FILE = MEASURED_DIR / "run.log"
logger = logging.getLogger("measure_real")
logger.setLevel(logging.INFO)

# Clear existing handlers to prevent duplicates
logger.handlers.clear()

file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s"))
logger.addHandler(file_handler)

stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s"))
logger.addHandler(stream_handler)


class TrackedGeminiService(GeminiService):
    """
    Subclass of GeminiService that records exactly which inference tier
    answered the request ('gemini', 'qwen', or 'gpt-oss').
    """
    def __init__(self):
        super().__init__()
        self.last_tier = "unknown"

    async def analyse_report(
        self,
        report_text: str,
        context_hint: str = "",
        language: str = "English",
        retry_instruction: str = "",
    ):
        self.last_tier = "unknown"
        enriched_text = f"{context_hint}\n\n{report_text}" if context_hint else report_text
        full_prompt = build_analysis_prompt(
            enriched_text,
            language=language,
            retry_instruction=retry_instruction,
        )

        # ── Attempt 1: Gemini ────────────────────────────────────────────────
        try:
            from google.genai import types
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    topP=0.95,
                    maxOutputTokens=8192,
                    responseMimeType="application/json",
                ),
            )
            if response and response.text:
                parsed = extract_json_from_text(response.text)
                self.last_tier = "gemini"
                return parsed
        except Exception as gemini_exc:
            logger.warning(f"Tier-1 (Gemini) failed: {gemini_exc}. Falling back to Groq...")

        # ── Attempt 2: Groq qwen3.6-27b ─────────────────────────────────────
        groq = self._get_groq()
        if groq:
            try:
                parsed = await groq.analyse_report(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction,
                )
                self.last_tier = "qwen"
                return parsed
            except Exception as groq_exc:
                logger.warning(f"Tier-2 (Qwen) failed: {groq_exc}. Falling back to reasoning...")

            # ── Attempt 3: Groq gpt-oss-120b reasoning ──────────────────────
            try:
                parsed = await groq.reasoning_fallback(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction,
                )
                self.last_tier = "gpt-oss"
                return parsed
            except Exception as reasoning_exc:
                raise RuntimeError(
                    f"All AI providers failed. Groq reasoning error: {reasoning_exc}"
                ) from reasoning_exc

        raise RuntimeError("Gemini API failed and Groq fallback is unavailable.")


def extract_ai_readable_text(ai_data: dict) -> str:
    """
    Build the AI text using the REAL schema keys:
    summary, medical_terms[].simple_explanation, medicines[].purpose,
    recommendations, doctor_questions.
    """
    parts = []
    
    # 1. summary
    summary = ai_data.get("summary")
    if isinstance(summary, str) and summary.strip():
        parts.append(summary.strip())

    # 2. medical_terms[].simple_explanation
    for term_item in ai_data.get("medical_terms", []):
        if isinstance(term_item, dict):
            exp = term_item.get("simple_explanation")
            if isinstance(exp, str) and exp.strip():
                parts.append(exp.strip())

    # 3. medicines[].purpose
    for med_item in ai_data.get("medicines", []):
        if isinstance(med_item, dict):
            purpose = med_item.get("purpose")
            if isinstance(purpose, str) and purpose.strip():
                parts.append(purpose.strip())

    # 4. recommendations
    for r in ai_data.get("recommendations", []):
        if isinstance(r, str) and r.strip():
            parts.append(r.strip())

    # 5. doctor_questions
    for q in ai_data.get("doctor_questions", []):
        if isinstance(q, str) and q.strip():
            parts.append(q.strip())

    return " ".join(parts).strip()


def compute_readability_metrics(text: str) -> tuple[float, float]:
    """Compute FKGL and FRES using textstat."""
    if not text or len(text.strip().split()) < 3:
        return 0.0, 0.0
    try:
        fkgl = round(float(textstat.flesch_kincaid_grade(text)), 2)
    except Exception:
        fkgl = 0.0
    try:
        fres = round(float(textstat.flesch_reading_ease(text)), 2)
    except Exception:
        fres = 0.0
    return fkgl, fres


def load_existing_csv(csv_path: Path) -> dict[str, dict]:
    """Load previously completed rows for resumability."""
    if not csv_path.exists():
        return {}
    results = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    if not lines:
        return {}
    header = [h.strip() for h in lines[0].strip().split(",")]
    for line in lines[1:]:
        if not line.strip():
            continue
        parts = [p.strip() for p in line.strip().split(",")]
        if len(parts) >= len(header):
            row = dict(zip(header, parts))
            results[row["filename"]] = row
    return results


def write_csv_row(csv_path: Path, row: dict, is_first: bool = False):
    """Write or append a row to the CSV file."""
    headers = [
        "filename", "ocr_s", "clean_s", "llm_s", "total_s",
        "tier", "fkgl_orig", "fkgl_ai", "fres_orig", "fres_ai", "error"
    ]
    mode = "w" if is_first else "a"
    with open(csv_path, mode, encoding="utf-8") as f:
        if is_first:
            f.write(",".join(headers) + "\n")
        if row:
            line = ",".join(str(row.get(h, "")) for h in headers) + "\n"
            f.write(line)


async def main():
    logger.info("=== Starting MedExplain AI Real Measurement Pipeline ===")
    
    # ── Step 1: Sample 30 images with fixed seed 42 ──────────────────────────
    all_files = sorted([f for f in os.listdir(DISCHARGE_DIR) if f.endswith(".jpg")])
    rng = random.Random(42)
    sample_files = rng.sample(all_files, 30)
    
    sample_list_path = MEASURED_DIR / "sample_list.txt"
    with open(sample_list_path, "w", encoding="utf-8") as f:
        for fname in sample_files:
            f.write(fname + "\n")
    logger.info(f"Sampled {len(sample_files)} images (seed=42). Saved list to {sample_list_path}")

    # ── Check existing progress for resumability ─────────────────────────────
    csv_path = MEASURED_DIR / "latency_readability.csv"
    existing_rows = load_existing_csv(csv_path)
    if not csv_path.exists() or len(existing_rows) == 0:
        # Write header
        write_csv_row(csv_path, {}, is_first=True)

    # Initialize agents
    ocr_agent = OCRAgent()
    simp_agent = SimplificationAgent()
    entity_agent = MedicalEntityAgent()
    safety_agent = SafetyAgent()
    gemini_service = TrackedGeminiService()

    completed_records = []

    for idx, fname in enumerate(sample_files, 1):
        doc_stem = Path(fname).stem
        ocr_file = OCR_DIR / f"{doc_stem}.txt"
        ai_file = AI_DIR / f"{doc_stem}.json"
        img_path = DISCHARGE_DIR / fname

        logger.info(f"[{idx}/30] Processing {fname}...")

        # Resumability check
        if fname in existing_rows and existing_rows[fname].get("error") == "":
            prev = existing_rows[fname]
            logger.info(f"  -> Skipping {fname}: already measured (total_s={prev.get('total_s')}s, tier={prev.get('tier')})")
            completed_records.append({
                "filename": fname,
                "ocr_s": float(prev["ocr_s"]),
                "clean_s": float(prev["clean_s"]),
                "llm_s": float(prev["llm_s"]),
                "total_s": float(prev["total_s"]),
                "tier": prev["tier"],
                "fkgl_orig": float(prev["fkgl_orig"]),
                "fkgl_ai": float(prev["fkgl_ai"]),
                "fres_orig": float(prev["fres_orig"]),
                "fres_ai": float(prev["fres_ai"]),
                "error": "",
            })
            continue

        row = {
            "filename": fname,
            "ocr_s": 0.0,
            "clean_s": 0.0,
            "llm_s": 0.0,
            "total_s": 0.0,
            "tier": "none",
            "fkgl_orig": 0.0,
            "fkgl_ai": 0.0,
            "fres_orig": 0.0,
            "fres_ai": 0.0,
            "error": "",
        }

        try:
            # 1. OCR Stage
            t0 = time.perf_counter()
            raw_ocr = ocr_agent.extract_from_image(str(img_path))
            ocr_s = time.perf_counter() - t0
            row["ocr_s"] = round(ocr_s, 2)
            
            # Save raw OCR text
            with open(ocr_file, "w", encoding="utf-8") as f:
                f.write(raw_ocr)
            ocr_words = len(raw_ocr.split())

            # 2. Text Cleaning
            t1 = time.perf_counter()
            cleaned_text = simp_agent.clean(raw_ocr)
            clean_s = time.perf_counter() - t1
            row["clean_s"] = round(clean_s, 3)

            # 3. Pre-generation validation
            is_suff, err_msg = safety_agent.is_text_sufficient(cleaned_text)
            if not is_suff:
                raise ValueError(f"Insufficient text: {err_msg}")

            # 4. Context Enrichment
            entities = entity_agent.analyse(cleaned_text)
            context_hint = entity_agent.enrich_prompt_context(entities)

            # 5. LLM Stage
            t2 = time.perf_counter()
            ai_json = await gemini_service.analyse_report(
                report_text=cleaned_text,
                context_hint=context_hint,
                language="English"
            )
            llm_s = time.perf_counter() - t2
            row["llm_s"] = round(llm_s, 2)
            row["tier"] = gemini_service.last_tier
            row["total_s"] = round(ocr_s + clean_s + llm_s, 2)

            # Run safety validations as in ResponseAgent
            validated = validate_report_json(ai_json)
            validated = validate_test_results(validated, language="English")
            final_ai = safety_agent.validate(validated, cleaned_text)

            # Save full AI JSON
            with open(ai_file, "w", encoding="utf-8") as f:
                json.dump(final_ai, f, indent=2, ensure_ascii=False)

            # 6. Readability computation
            ai_readable_text = extract_ai_readable_text(final_ai)
            ai_words = len(ai_readable_text.split())

            fkgl_orig, fres_orig = compute_readability_metrics(raw_ocr)
            fkgl_ai, fres_ai = compute_readability_metrics(ai_readable_text)

            row["fkgl_orig"] = fkgl_orig
            row["fkgl_ai"] = fkgl_ai
            row["fres_orig"] = fres_orig
            row["fres_ai"] = fres_ai

            logger.info(
                f"  -> SUCCESS: OCR={ocr_s:.2f}s, LLM={llm_s:.2f}s (Tier: {row['tier']}) | "
                f"FKGL: {fkgl_orig:.1f} -> {fkgl_ai:.1f} | FRES: {fres_orig:.1f} -> {fres_ai:.1f} | "
                f"Words: {ocr_words} -> {ai_words}"
            )
            completed_records.append(row)

        except Exception as exc:
            logger.error(f"  -> FAILED on {fname}: {exc}")
            row["error"] = str(exc).replace(",", ";")
            completed_records.append(row)

        # Write row to CSV
        write_csv_row(csv_path, row)

        # Sleep 2.0s between API calls to strictly avoid rate limiting
        await asyncio.sleep(2.0)

    # ── Step 5: Write summary.json ───────────────────────────────────────────
    successful_runs = [r for r in completed_records if not r.get("error")]
    n_attempted = len(completed_records)
    n_succeeded = len(successful_runs)

    def calc_stats(values: list[float]) -> dict:
        if not values:
            return {"mean": 0.0, "sd": 0.0, "median": 0.0, "min": 0.0, "max": 0.0}
        arr = np.array(values)
        return {
            "mean": round(float(np.mean(arr)), 2),
            "sd": round(float(np.std(arr, ddof=1) if len(arr) > 1 else 0.0), 2),
            "median": round(float(np.median(arr)), 2),
            "min": round(float(np.min(arr)), 2),
            "max": round(float(np.max(arr)), 2),
        }

    summary = {
        "n_attempted": n_attempted,
        "n_succeeded": n_succeeded,
        "success_rate_percent": round((n_succeeded / n_attempted) * 100, 1) if n_attempted else 0.0,
        "tier_distribution": {
            tier: sum(1 for r in successful_runs if r.get("tier") == tier)
            for tier in ["gemini", "qwen", "gpt-oss"]
        },
        "metrics": {
            "ocr_s": calc_stats([r["ocr_s"] for r in successful_runs]),
            "clean_s": calc_stats([r["clean_s"] for r in successful_runs]),
            "llm_s": calc_stats([r["llm_s"] for r in successful_runs]),
            "total_s": calc_stats([r["total_s"] for r in successful_runs]),
            "fkgl_orig": calc_stats([r["fkgl_orig"] for r in successful_runs]),
            "fkgl_ai": calc_stats([r["fkgl_ai"] for r in successful_runs]),
            "fres_orig": calc_stats([r["fres_orig"] for r in successful_runs]),
            "fres_ai": calc_stats([r["fres_ai"] for r in successful_runs]),
        },
        "statistical_tests": {},
        "note": "Original-text scores are computed on raw OCR output, which may contain OCR noise."
    }

    # Wilcoxon signed-rank tests for paired readability comparison
    if n_succeeded >= 5:
        fkgl_orig_list = [r["fkgl_orig"] for r in successful_runs]
        fkgl_ai_list = [r["fkgl_ai"] for r in successful_runs]
        fres_orig_list = [r["fres_orig"] for r in successful_runs]
        fres_ai_list = [r["fres_ai"] for r in successful_runs]

        try:
            w_fkgl = stats.wilcoxon(fkgl_orig_list, fkgl_ai_list)
            summary["statistical_tests"]["wilcoxon_fkgl"] = {
                "statistic": float(w_fkgl.statistic),
                "p_value": float(w_fkgl.pvalue)
            }
        except Exception as e:
            summary["statistical_tests"]["wilcoxon_fkgl"] = {"error": str(e)}

        try:
            w_fres = stats.wilcoxon(fres_orig_list, fres_ai_list)
            summary["statistical_tests"]["wilcoxon_fres"] = {
                "statistic": float(w_fres.statistic),
                "p_value": float(w_fres.pvalue)
            }
        except Exception as e:
            summary["statistical_tests"]["wilcoxon_fres"] = {"error": str(e)}

    summary_path = MEASURED_DIR / "summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info("=== Measurement Complete ===")
    logger.info(f"Attempted: {n_attempted}, Succeeded: {n_succeeded}")
    logger.info(f"Summary JSON saved to {summary_path}")
    logger.info(f"CSV saved to {csv_path}")


if __name__ == "__main__":
    asyncio.run(main())
