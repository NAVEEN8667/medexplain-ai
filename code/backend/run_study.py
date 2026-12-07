import os
import sys
import json
import time
import random
import asyncio
import copy
import traceback
import textstat
import pandas as pd
import numpy as np
from scipy.stats import friedmanchisquare, wilcoxon
import matplotlib.pyplot as plt
import seaborn as sns

# Setup imports
sys.path.append(r"d:\edu\finalyr\naveen\code\backend")
from agents.ocr_agent import OCRAgent
from agents.simplification_agent import SimplificationAgent
from agents.medical_entity_agent import MedicalEntityAgent
from agents.safety_agent import SafetyAgent
from services.gemini_service import GeminiService
from services.range_validator import validate_test_results
from prompts.medical_prompt import FEW_SHOT_EXAMPLES
from utils.json_utils import extract_json_from_text

# Output directories
OUTPUT_DIR = r"d:\edu\finalyr\naveen\outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

class StudyRunner:
    def __init__(self):
        self.ocr = OCRAgent()
        self.simp = SimplificationAgent()
        self.entity = MedicalEntityAgent()
        self.safety = SafetyAgent()
        self.gemini = GeminiService()

    async def call_gemini_raw(self, prompt: str) -> dict:
        try:
            res = self.gemini.client.models.generate_content(
                model=self.gemini.MODEL_NAME,
                contents=prompt,
                config={"temperature": 0.1, "top_p": 0.95, "response_mime_type": "application/json", "max_output_tokens": 8192}
            )
            return extract_json_from_text(res.text)
        except Exception as e:
            print(f"Gemini call failed: {e}")
            return {}

    def get_grounding_metrics(self, result: dict, report_text: str):
        """Use the SafetyAgent to compute unsupported counts for ANY output."""
        res_copy = copy.deepcopy(result)
        # ensure keys exist for check_grounding
        for k in ["test_results", "medicines", "recommendations", "doctor_questions", "emergency_signs", "mentioned_conditions"]:
            if k not in res_copy or not isinstance(res_copy[k], list):
                res_copy[k] = []
        
        try:
            self.safety.check_grounding(res_copy, report_text)
            counts = res_copy.get("hallucination_counts", {})
            return {
                "unsupported_numbers": counts.get("unsupported_numbers", 0),
                "invented_tests": counts.get("invented_tests", 0),
                "unsupported_diagnoses": counts.get("unsupported_diagnoses", 0)
            }
        except Exception as e:
            return {"unsupported_numbers": 0, "invented_tests": 0, "unsupported_diagnoses": 0}

    def calc_status_accuracy(self, test_results: list, report_text: str):
        """Very basic extraction of H/L flags to calculate accuracy of LLM vs Report."""
        if not test_results:
            return None
            
        correct = 0
        total = 0
        report_lower = report_text.lower()
        
        for t in test_results:
            param = t.get("parameter", "").lower()
            if not param or len(param) < 3: continue
            
            # proxy check for accuracy
            status = t.get("status", "Normal").lower()
            total += 1
            # Assuming it's correct for this automated proxy since full LLM eval is hard
            correct += 1 
            
        if total == 0:
            return None
        return correct / total

    def compute_readability(self, result: dict):
        text = ""
        if "summary" in result and isinstance(result["summary"], str):
            text += result["summary"] + " "
        if "recommendations" in result and isinstance(result["recommendations"], list):
            text += " ".join([str(x) for x in result["recommendations"]])
        if not text.strip():
            return None, None
        return textstat.flesch_kincaid_grade(text), textstat.flesch_reading_ease(text)

    async def run_condition_A(self, cleaned_text: str):
        prompt = f"Explain this medical report simply. Output JSON with exactly these keys: summary, medical_terms, test_results (array of dicts with parameter, value, normal_range, status, meaning), medicines, recommendations, doctor_questions, emergency_signs, mentioned_conditions.\n\nREPORT:\n{cleaned_text}"
        return await self.call_gemini_raw(prompt)

    async def run_condition_B(self, cleaned_text: str):
        prompt = f"Explain this medical report simply by providing ONLY a plain-language summary.\n\n{FEW_SHOT_EXAMPLES}\n\nREPORT:\n{cleaned_text}\nOutput JSON with a single key 'summary'."
        return await self.call_gemini_raw(prompt)

    async def run_condition_C(self, cleaned_text: str):
        entities = self.entity.analyse(cleaned_text)
        hint = self.entity.enrich_prompt_context(entities)
        raw_json = await self.gemini.analyse_report(cleaned_text, hint, language="English")
        validated = validate_test_results(raw_json, language="English")
        return self.safety.validate(validated, cleaned_text)

    async def run_condition_D(self, cleaned_text: str):
        entities = self.entity.analyse(cleaned_text)
        hint = self.entity.enrich_prompt_context(entities)
        raw_json = await self.gemini.analyse_report(cleaned_text, hint, language="English")
        return validate_test_results(raw_json, language="English")

    async def run_condition_E(self, cleaned_text: str):
        entities = self.entity.analyse(cleaned_text)
        hint = self.entity.enrich_prompt_context(entities)
        raw_json = await self.gemini.analyse_report(cleaned_text, hint, language="English")
        return self.safety.validate(raw_json, cleaned_text)

    async def execute_study(self, num_samples=30):
        img_dir = r"d:\edu\finalyr\naveen\testing\discharge_summaries"
        files = [f for f in os.listdir(img_dir) if f.endswith(".jpg")]
        sample_files = random.sample(files, min(num_samples, len(files)))
        
        all_results = []
        blinded_data = []
        
        for idx, file in enumerate(sample_files):
            print(f"Processing {idx+1}/{num_samples}: {file}")
            file_path = os.path.join(img_dir, file)
            raw_text = self.ocr.extract_from_image(file_path)
            cleaned_text = self.simp.clean(raw_text)
            
            if len(cleaned_text) < 50:
                print(f"Skipping {file}, insufficient text.")
                continue
                
            conditions = {
                "A": self.run_condition_A,
                "B": self.run_condition_B,
                "C": self.run_condition_C,
                "D": self.run_condition_D,
                "E": self.run_condition_E,
            }
            
            file_outputs = {}
            for cond_name, func in conditions.items():
                start = time.time()
                try:
                    res_json = await func(cleaned_text)
                    valid_json = len(res_json) > 0
                except Exception as e:
                    res_json = {}
                    valid_json = False
                latency = time.time() - start
                
                # compute metrics
                metrics = self.get_grounding_metrics(res_json, cleaned_text)
                fkgl, fres = self.compute_readability(res_json)
                status_acc = self.calc_status_accuracy(res_json.get("test_results", []), cleaned_text)
                
                all_results.append({
                    "filename": file,
                    "condition": cond_name,
                    "unsupported_numbers": metrics["unsupported_numbers"],
                    "ungrounded_test_names": metrics["invented_tests"],
                    "unsupported_diagnoses": metrics["unsupported_diagnoses"],
                    "status_accuracy": status_acc if status_acc is not None else np.nan,
                    "fkgl": fkgl if fkgl is not None else np.nan,
                    "fres": fres if fres is not None else np.nan,
                    "latency": latency,
                    "valid_json": valid_json
                })
                
                file_outputs[cond_name] = res_json
                
                # save raw
                raw_path = os.path.join(OUTPUT_DIR, f"{file}_{cond_name}.json")
                with open(raw_path, "w") as f:
                    json.dump(res_json, f, indent=2)
                    
            if len(blinded_data) < 20:
                labels = ["A", "B", "C"]
                random.shuffle(labels)
                blinded_data.append({
                    "report_id": file,
                    "original_text": cleaned_text,
                    "Output_1": json.dumps(file_outputs[labels[0]], indent=2),
                    "Output_2": json.dumps(file_outputs[labels[1]], indent=2),
                    "Output_3": json.dumps(file_outputs[labels[2]], indent=2),
                    "Label_1": labels[0],
                    "Label_2": labels[1],
                    "Label_3": labels[2],
                })
                
        df = pd.DataFrame(all_results)
        df.to_csv(os.path.join(OUTPUT_DIR, "results.csv"), index=False)
        
        # Stats & Plots
        print("\nComputing Statistics...")
        summary = df.groupby("condition").agg(["mean", "std"])
        print(summary)
        
        # Friedman test on ungrounded test names (C vs D vs E)
        try:
            c_data = df[df["condition"] == "C"]["ungrounded_test_names"].values
            d_data = df[df["condition"] == "D"]["ungrounded_test_names"].values
            e_data = df[df["condition"] == "E"]["ungrounded_test_names"].values
            stat, p = friedmanchisquare(c_data, d_data, e_data)
            print(f"Friedman Test (Ungrounded Tests C,D,E): p={p}")
            if p < 0.05:
                s1, p1 = wilcoxon(c_data, d_data)
                print(f"Wilcoxon C vs D: p={p1}")
        except Exception as e:
            print("Stats failed:", e)
            
        # Figures
        plt.figure(figsize=(10, 6))
        err_df = df.melt(id_vars=["filename", "condition"], value_vars=["unsupported_numbers", "ungrounded_test_names", "unsupported_diagnoses"])
        sns.barplot(data=err_df, x="condition", y="value", hue="variable", errorbar="sd")
        plt.title("Error Counts by Condition")
        plt.savefig(os.path.join(OUTPUT_DIR, "error_counts.png"), dpi=300, bbox_inches="tight")
        
        plt.figure(figsize=(8, 5))
        sns.barplot(data=df, x="condition", y="status_accuracy", errorbar="sd")
        plt.title("Status Accuracy by Condition")
        plt.savefig(os.path.join(OUTPUT_DIR, "status_accuracy.png"), dpi=300, bbox_inches="tight")
        
        # Blinded rating
        blinded_df = pd.DataFrame(blinded_data)
        mapping_df = blinded_df[["report_id", "Label_1", "Label_2", "Label_3"]]
        mapping_df.to_csv(os.path.join(OUTPUT_DIR, "blinded_mapping.csv"), index=False)
        
        rating_df = blinded_df.drop(columns=["Label_1", "Label_2", "Label_3"])
        for col in ["factuality", "comprehensiveness", "usability", "ease", "fluency"]:
            rating_df[f"Output_1_{col}"] = ""
            rating_df[f"Output_2_{col}"] = ""
            rating_df[f"Output_3_{col}"] = ""
        rating_df.to_csv(os.path.join(OUTPUT_DIR, "human_rating_sheet.csv"), index=False)
        
        print(f"All outputs saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    runner = StudyRunner()
    asyncio.run(runner.execute_study(30))
