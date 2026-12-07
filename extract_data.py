import os
import json
import time
from datetime import datetime
import re
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    outputs_dir = os.path.join(os.path.dirname(__file__), "testing", "outputs")
    files = ["r1_en.json", "r2_en.json", "r3_en.json", "r3_ta.json"]
    
    print("--- 1. LATEST SAVED OUTPUTS & TIMES ---")
    now = datetime.now()
    for file in files:
        path = os.path.join(outputs_dir, file)
        mtime = os.path.getmtime(path)
        mtime_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
        print(f"File: {file} | Last Modified: {mtime_str}")
        
    print("\n--- TABLES & FLAGS ---")
    for file in files:
        path = os.path.join(outputs_dir, file)
        print(f"\n[{file}]")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            d = data.get("data", data)
            
            print(f"{'parameter':<20} | {'value':<15} | {'normal_range':<20} | {'llm_status':<15} | {'final status':<15} | {'status_source':<15} | {'range_source':<15} | {'critical'}")
            print("-" * 145)
            for item in d.get("test_results", []):
                print(f"{item.get('parameter', ''):<20} | {item.get('value', ''):<15} | {item.get('normal_range', ''):<20} | {item.get('llm_status', ''):<15} | {item.get('status', ''):<15} | {item.get('status_source', ''):<15} | {item.get('range_source', ''):<15} | {item.get('critical', False)}")
            
            print("\nemergency_signs:")
            for s in d.get("emergency_signs", []):
                print(f" - {s}")
                
            print("\nsafety_flags:")
            for f in d.get("safety_flags", []):
                print(f" - {f}")

    print("\n--- 2. TAMIL TERMS IN r3_ta.json ---")
    ta_terms = ["நீரிழிவு", "இதய நோய்", "இரத்த சோகை", "உயர் இரத்த அழுத்தம்", "சிறுநீரக செயலிழப்பு"]
    
    with open(os.path.join(outputs_dir, "r3_ta.json"), "r", encoding="utf-8") as f:
        ta_data = json.load(f).get("data", {})
    
    def search_dict(d, path=""):
        if isinstance(d, dict):
            for k, v in d.items():
                search_dict(v, f"{path}.{k}" if path else k)
        elif isinstance(d, list):
            for i, v in enumerate(d):
                search_dict(v, f"{path}[{i}]")
        elif isinstance(d, str):
            for term in ta_terms:
                if term in d:
                    sentences = [s.strip() for s in d.split('.') if term in s]
                    for sentence in sentences:
                        print(f"Term: {term} | Field: {path} | Sentence: {sentence}")
                        if "ஆபத்து" in sentence or "அபாயம்" in sentence or "risk" in sentence.lower():
                            print(f"  -> Contains risk word")

    search_dict(ta_data)

    print("\n--- EN TERMS IN r3_en.json ---")
    en_terms = ["diabetes", "diabetic", "heart disease", "cardiovascular", "cardiac"]
    
    with open(os.path.join(outputs_dir, "r3_en.json"), "r", encoding="utf-8") as f:
        en_data = json.load(f).get("data", {})
        
    def search_en(d, path=""):
        if isinstance(d, dict):
            for k, v in d.items():
                search_en(v, f"{path}.{k}" if path else k)
        elif isinstance(d, list):
            for i, v in enumerate(d):
                search_en(v, f"{path}[{i}]")
        elif isinstance(d, str):
            d_lower = d.lower()
            for term in en_terms:
                if term in d_lower:
                    sentences = [s.strip() for s in d.split('.') if term in s.lower()]
                    for sentence in sentences:
                        print(f"Term: {term} | Field: {path} | Sentence: {sentence}")

    search_en(en_data)

if __name__ == "__main__":
    main()
