import os
import sys
import json
import asyncio
from dotenv import load_dotenv

load_dotenv()
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.response_agent import ResponseAgent

async def run_case_study():
    img_path = r"d:\edu\finalyr\naveen\testing\discharge_summaries\med_doc_discharge_summary_200001_noisy.jpg"
    agent = ResponseAgent()
    
    print(f"Extracting EasyOCR text for {img_path}...")
    ocr_raw = agent.ocr.extract_from_image(img_path)
    
    print("Running MedExplain AI pipeline...")
    cleaned_text = agent.simplification.clean(ocr_raw)
    entities = agent.entity_agent.analyse(cleaned_text)
    context_hint = agent.entity_agent.enrich_prompt_context(entities)
    
    json_resp = await agent.gemini.analyse_report(
        report_text=cleaned_text,
        context_hint=context_hint,
        language="English"
    )
    
    case_study_data = {
        "image_path": img_path,
        "ocr_raw": ocr_raw,
        "cleaned_text": cleaned_text,
        "medexplain_output": json_resp
    }
    
    out_json = r"d:\edu\finalyr\naveen\testing\fig7_case_study.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(case_study_data, f, indent=2)
        
    print(f"Case study data saved to {out_json}")

if __name__ == "__main__":
    asyncio.run(run_case_study())
