import sys
import json
import os
import pprint

# Ensure backend can be imported
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from agents.safety_agent import SafetyAgent
import pymupdf

def get_report_text(pdf_path):
    doc = pymupdf.open(pdf_path)
    return "\n".join([page.get_text() for page in doc])

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    
    # We will tamper with r1_en.json and run it through SafetyAgent with report1_cbc.pdf as the source text
    json_path = os.path.join(os.path.dirname(__file__), "outputs", "r1_en.json")
    pdf_path = os.path.join(os.path.dirname(__file__), "samples", "report1_cbc.pdf")
    
    if not os.path.exists(json_path) or not os.path.exists(pdf_path):
        print("Missing r1_en.json or report1_cbc.pdf.")
        return
        
    with open(json_path, "r", encoding="utf-8") as f:
        result_json = json.load(f)
        
    # extract the data section
    data = result_json.get("data", result_json)
    
    # Tamper 1: Invented Number
    if "summary" in data:
        data["summary"] += " Your blood pressure is 185/110."
        
    # Tamper 2: Invented Test
    if "test_results" in data:
        data["test_results"].append({
            "parameter": "Magic Test Parameter",
            "value": "999 mg/dL",
            "normal_range": "0-10",
            "status": "Seriously Abnormal",
            "meaning": "Invented"
        })
        
    # Tamper 3: Unsupported Diagnosis
    if "recommendations" in data:
        data["recommendations"].append("Since you have severe diabetes, start insulin.")
        
    report_text = get_report_text(pdf_path)
    
    agent = SafetyAgent()
    print("Running SafetyAgent.check_grounding on tampered JSON...")
    flags = agent.check_grounding(data, report_text)
    
    print("\nGenerated Safety Flags:")
    pprint.pprint(flags)
    
    print("\nHallucination Counts:")
    pprint.pprint(data.get("hallucination_counts", {}))

if __name__ == "__main__":
    main()
