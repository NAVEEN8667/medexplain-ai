"""
test_retry_runner.py - Run 5 flagged OCR texts through the real ResponseAgent grounding retry pipeline.
No mocks: uses live GeminiService fallback cascade with 3s sleep between calls.
"""

import os
import sys
import json
import time
import asyncio
from pathlib import Path

from dotenv import load_dotenv

# Ensure backend imports work
BACKEND_DIR = Path(__file__).resolve().parent.parent / "code" / "backend"
REPO_ROOT = BACKEND_DIR.parent.parent
sys.path.insert(0, str(BACKEND_DIR))
load_dotenv(BACKEND_DIR / ".env")

from agents.simplification_agent import SimplificationAgent
from agents.medical_entity_agent import MedicalEntityAgent
from agents.safety_agent import SafetyAgent
from services.gemini_service import GeminiService
from utils.json_utils import validate_report_json
from services.range_validator import validate_test_results

MEASURED_DIR = REPO_ROOT / "testing" / "measured"
OCR_DIR = MEASURED_DIR / "ocr"

DOC_NAMES = [
    "med_doc_discharge_summary_200016_noisy",
    "med_doc_discharge_summary_200053_noisy",
    "med_doc_discharge_summary_200072_noisy",
    "med_doc_discharge_summary_200102_noisy",
    "med_doc_discharge_summary_200333_noisy"
]


class TrackedCascadeService(GeminiService):
    def __init__(self):
        super().__init__()
        self.last_tier = "unknown"

    async def analyse_report(self, report_text: str, context_hint: str = "", language: str = "English", retry_instruction: str = ""):
        self.last_tier = "unknown"
        # 1. Gemini
        try:
            from google.genai import types
            from prompts.medical_prompt import build_analysis_prompt
            from utils.json_utils import extract_json_from_text
            
            enriched = f"{context_hint}\n\n{report_text}" if context_hint else report_text
            prompt = build_analysis_prompt(enriched, language=language, retry_instruction=retry_instruction)
            resp = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    topP=0.95,
                    maxOutputTokens=8192,
                    responseMimeType="application/json"
                )
            )
            if resp and resp.text:
                parsed = extract_json_from_text(resp.text)
                self.last_tier = "gemini"
                return parsed
        except Exception as e:
            pass
            
        # 2. Groq Qwen
        groq = self._get_groq()
        if groq:
            try:
                parsed = await groq.analyse_report(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction
                )
                self.last_tier = "qwen"
                return parsed
            except Exception as e:
                pass
                
            # 3. Groq GPT-OSS
            try:
                parsed = await groq.reasoning_fallback(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction
                )
                self.last_tier = "gpt-oss"
                return parsed
            except Exception as e:
                raise RuntimeError(f"All tiers failed: {e}") from e
                
        raise RuntimeError("No available AI service.")


async def process_document(doc_stem: str, ai_service: TrackedCascadeService):
    ocr_file = OCR_DIR / f"{doc_stem}.txt"
    raw_ocr = ocr_file.read_text(encoding="utf-8")
    
    simp = SimplificationAgent()
    entity = MedicalEntityAgent()
    safety = SafetyAgent()
    
    cleaned_text = simp.clean(raw_ocr)
    entities = entity.analyse(cleaned_text)
    context_hint = entity.enrich_prompt_context(entities)
    
    tier_used = "unknown"
    retry_count = 0
    flags_before = []
    flags_after = []
    flag_disappeared = "no"
    
    print(f"\nProcessing {doc_stem}...")
    
    # Attempt 0
    t0 = time.perf_counter()
    raw_json = await ai_service.analyse_report(
        report_text=cleaned_text,
        context_hint=context_hint,
        language="English",
        retry_instruction=""
    )
    tier_used = ai_service.last_tier
    lat0 = time.perf_counter() - t0
    print(f"  Attempt 0 finished in {lat0:.2f}s (Tier: {tier_used})")
    
    v = validate_report_json(raw_json)
    v = validate_test_results(v, language="English")
    res0 = safety.validate(v, cleaned_text)
    flags_before = [f for f in res0.get("safety_flags", []) if f.get("type") == "unsupported_diagnosis"]
    print(f"  Attempt 0 unsupported_diagnosis flags: {len(flags_before)}")
    for fl in flags_before:
        print(f"    - {fl.get('term')} in {fl.get('field')}")
        
    if flags_before:
        retry_count = 1
        bad_terms = []
        for f in flags_before:
            term = f.get("term") or f.get("concept")
            if term:
                t_str = str(term).strip()
                if not any(t_str.lower() == b.lower() for b in bad_terms):
                    bad_terms.append(t_str)
            else:
                det = f.get("detail", "").strip()
                if det and not any(det.lower() == b.lower() for b in bad_terms):
                    bad_terms.append(det)
                    
        bad_list_str = ", ".join(bad_terms)
        retry_instruction = f"Your previous answer mentioned {bad_list_str}, which is not in the report. Regenerate without mentioning it."
        print(f"  Retrying (Attempt 1) with instruction: '{retry_instruction}'")
        
        await asyncio.sleep(3.0)
        
        t1 = time.perf_counter()
        raw_json1 = await ai_service.analyse_report(
            report_text=cleaned_text,
            context_hint=context_hint,
            language="English",
            retry_instruction=retry_instruction
        )
        tier_used = ai_service.last_tier
        lat1 = time.perf_counter() - t1
        print(f"  Attempt 1 finished in {lat1:.2f}s (Tier: {tier_used})")
        
        v1 = validate_report_json(raw_json1)
        v1 = validate_test_results(v1, language="English")
        res1 = safety.validate(v1, cleaned_text)
        flags_after = [f for f in res1.get("safety_flags", []) if f.get("type") == "unsupported_diagnosis"]
        print(f"  Attempt 1 unsupported_diagnosis flags: {len(flags_after)}")
        for fl in flags_after:
            print(f"    - {fl.get('term')} in {fl.get('field')}")
            
        if len(flags_after) < len(flags_before):
            flag_disappeared = "yes" if len(flags_after) == 0 else "partial"
        else:
            flag_disappeared = "no"
    else:
        flag_disappeared = "N/A (clean in attempt 0)"
        
    await asyncio.sleep(3.0)
    
    return {
        "filename": doc_stem,
        "tier_used": tier_used,
        "retry_count": retry_count,
        "flags_before": [f.get("term") for f in flags_before],
        "flags_after": [f.get("term") for f in flags_after],
        "flag_disappeared": flag_disappeared
    }


async def main():
    service = TrackedCascadeService()
    results = []
    for doc in DOC_NAMES:
        try:
            r = await process_document(doc, service)
            results.append(r)
        except Exception as exc:
            print(f"FAILED on {doc}: {exc}")
            results.append({
                "filename": doc,
                "tier_used": "failed",
                "retry_count": 0,
                "flags_before": ["ERROR: " + str(exc)],
                "flags_after": [],
                "flag_disappeared": "failed"
            })
            
    print("\n" + "=" * 90)
    print("RETRY RUNNER RESULTS TABLE")
    print("=" * 90)
    print(f"{'Filename':<42} | {'Tier':<8} | {'Retry':<5} | {'Before':<12} | {'After':<10} | {'Disappeared?'}")
    print("-" * 90)
    for r in results:
        bef = ", ".join(r["flags_before"]) if r["flags_before"] else "none"
        aft = ", ".join(r["flags_after"]) if r["flags_after"] else "none"
        print(f"{r['filename']:<42} | {r['tier_used']:<8} | {r['retry_count']:<5} | {bef:<12} | {aft:<10} | {r['flag_disappeared']}")
    print("=" * 90)

    # Save to JSON
    out_file = MEASURED_DIR / "real_retry_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Saved results to {out_file}")

if __name__ == "__main__":
    asyncio.run(main())
