import requests
import json
import re
from pathlib import Path

# Need to extract text from PDF to check if word exists in report
import fitz

API_URL = "http://127.0.0.1:8000/api"
SAMPLES_DIR = Path(r"d:\edu\finalyr\naveen\testing\samples")

FILES_TO_RUN = [
    "report2_critical.pdf",
    "report3_lipid_hba1c.pdf"
]

FORBIDDEN_WORDS = [
    "kidney", "filtering", "heart", "cardiovascular", "liver",
    "significantly", "slightly", "very", "markedly"
]

def extract_pdf_text(filepath):
    text = ""
    with fitz.open(filepath) as pdf:
        for page in pdf:
            text += page.get_text() + "\n"
    return text.lower()

def run_evaluation():
    all_hits = []

    for filename in FILES_TO_RUN:
        filepath = SAMPLES_DIR / filename
        print(f"\n{'='*60}")
        print(f"RUNNING: {filename}")
        print(f"{'='*60}")

        # 1. Upload
        with open(filepath, "rb") as f:
            files = {"file": (filename, f, "application/pdf")}
            up_res = requests.post(f"{API_URL}/upload", files=files)
            if not up_res.ok:
                print(f"Upload failed: {up_res.text}")
                continue
            up_data = up_res.json()
            server_filepath = up_data["file_path"]

        # 2. Analyze
        payload = {
            "file_path": server_filepath,
            "filename": filename,
            "language": "English"
        }
        an_res = requests.post(f"{API_URL}/analyze", json=payload)
        if not an_res.ok:
            print(f"Analyze failed: {an_res.text}")
            continue

        result = an_res.json()
        
        data = result.get("data", {})
        
        # Print table
        print("\n--- TEST RESULTS TABLE ---")
        print(f"{'parameter':<25} | {'llm_status':<15} | {'final status':<20} | {'status_source':<15} | {'range_source'}")
        print("-" * 100)
        for t in data.get("test_results", []):
            print(f"{t.get('parameter', '')[:25]:<25} | {t.get('llm_status', '')[:15]:<15} | {t.get('status', '')[:20]:<20} | {t.get('status_source', '')[:15]:<15} | {t.get('range_source', '')}")

        # Print Texts
        print("\n--- TEXT FIELDS ---")
        for t in data.get("test_results", []):
            if "meaning" in t:
                print(f"[Meaning] {t.get('parameter')}: {t['meaning']}")
        
        for m in data.get("medical_terms", []):
            if "importance" in m:
                print(f"[Importance] {m.get('term')}: {m['importance']}")
                
        for m in data.get("medicines", []):
            if "purpose" in m:
                print(f"[Medicine Purpose] {m.get('name')}: {m['purpose']}")

        print(f"\n[Emergency Signs]: {data.get('emergency_signs', [])}")
        
        print("\n--- METADATA ---")
        print(f"Safety Flags: {result.get('safety_flags', [])}")
        print(f"Hallucination Counts: {result.get('hallucination_counts', {})}")

        # Search for forbidden words
        pdf_text = extract_pdf_text(filepath)
        
        def search_dict(d, current_path="root"):
            if isinstance(d, dict):
                for k, v in d.items():
                    search_dict(v, f"{current_path}.{k}")
            elif isinstance(d, list):
                for i, v in enumerate(d):
                    search_dict(v, f"{current_path}[{i}]")
            elif isinstance(d, str):
                val_lower = d.lower()
                for word in FORBIDDEN_WORDS:
                    if re.search(r'\b' + re.escape(word) + r'\b', val_lower):
                        in_report = word in pdf_text
                        all_hits.append({
                            "word": word,
                            "field": current_path,
                            "value": d,
                            "in_report": in_report,
                            "file": filename
                        })
        
        search_dict(result)

    print("\n" + "="*60)
    print("FORBIDDEN WORD SEARCH RESULTS")
    print("="*60)
    if not all_hits:
        print("no hits")
    else:
        for hit in all_hits:
            print(f"- File: {hit['file']}")
            print(f"  Field: {hit['field']}")
            print(f"  Word: '{hit['word']}'")
            print(f"  In Report: {hit['in_report']}")
            print(f"  Text: {hit['value']}\n")

if __name__ == "__main__":
    run_evaluation()
