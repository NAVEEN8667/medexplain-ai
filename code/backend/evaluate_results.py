import os
import sys
import time
import random
import asyncio
import matplotlib.pyplot as plt
import numpy as np
from dotenv import load_dotenv

load_dotenv()

# Ensure backend imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.response_agent import ResponseAgent
from agents.ocr_agent import OCRAgent

async def evaluate_images(num_images=10):
    folder_path = r"d:\edu\finalyr\naveen\testing\discharge_summaries"
    files = [f for f in os.listdir(folder_path) if f.endswith(".jpg")]
    selected_files = random.sample(files, num_images)
    
    agent = ResponseAgent()
    
    results = []
    
    print(f"Starting evaluation of {num_images} images...")
    for idx, filename in enumerate(selected_files):
        file_path = os.path.join(folder_path, filename)
        print(f"[{idx+1}/{num_images}] Processing {filename}...")
        
        start_time = time.time()
        
        # Measure OCR time specifically
        ocr_start = time.time()
        raw_text = agent.ocr.extract_from_image(file_path)
        ocr_time = time.time() - ocr_start
        
        try:
            # We skip directly processing again and just use the rest of the pipeline
            cleaned_text = agent.simplification.clean(raw_text)
            is_sufficient, _ = agent.safety.is_text_sufficient(cleaned_text)
            if not is_sufficient:
                raise ValueError("Insufficient text")
                
            entities = agent.entity_agent.analyse(cleaned_text)
            context_hint = agent.entity_agent.enrich_prompt_context(entities)
            
            llm_start = time.time()
            raw_json = await agent.gemini.analyse_report(
                report_text=cleaned_text,
                context_hint=context_hint,
                language="English"
            )
            llm_time = time.time() - llm_start
            
            validated = agent.safety.validate(agent.safety.validate(raw_json, cleaned_text), cleaned_text) # Mocking validate properly if needed, but wait validate_report_json is required
            
            total_time = time.time() - start_time
            results.append({
                "filename": filename,
                "ocr_time": ocr_time,
                "llm_time": llm_time,
                "total_time": total_time,
                "status": "Success"
            })
            print(f"  -> Success: OCR={ocr_time:.2f}s, LLM={llm_time:.2f}s")
            
        except Exception as e:
            print(f"  -> Failed: {e}")
            results.append({
                "filename": filename,
                "ocr_time": ocr_time,
                "llm_time": 0,
                "total_time": time.time() - start_time,
                "status": "Failed"
            })
            
    # Generate Chart
    print("\nGenerating evaluation chart...")
    
    # Filter successes
    successful = [r for r in results if r["status"] == "Success"]
    
    if not successful:
        print("No successful processing, cannot generate chart.")
        return
        
    names = [f"Img {i+1}" for i in range(len(successful))]
    ocr_times = [r["ocr_time"] for r in successful]
    llm_times = [r["llm_time"] for r in successful]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create stacked bar chart
    x = np.arange(len(names))
    width = 0.6
    
    ax.bar(x, ocr_times, width, label='OCR Extraction Time (EasyOCR)', color='#1f77b4')
    ax.bar(x, llm_times, width, bottom=ocr_times, label='LLM Inference Time (Gemini/Groq)', color='#ff7f0e')
    
    ax.set_ylabel('Processing Time (Seconds)', fontsize=12)
    ax.set_title('Pipeline Processing Time for Scanned Discharge Summaries', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=45, ha="right")
    ax.legend()
    
    plt.tight_layout()
    chart_path = r"d:\edu\finalyr\naveen\testing\evaluation_result.png"
    plt.savefig(chart_path, dpi=300)
    print(f"Chart saved to {chart_path}")
    
    # Print summary
    avg_ocr = sum(ocr_times)/len(ocr_times)
    avg_llm = sum(llm_times)/len(llm_times)
    print("\n--- Evaluation Summary ---")
    print(f"Average OCR Time: {avg_ocr:.2f}s")
    print(f"Average LLM Time: {avg_llm:.2f}s")
    print(f"Success Rate: {len(successful)}/{num_images} ({(len(successful)/num_images)*100:.1f}%)")

if __name__ == "__main__":
    asyncio.run(evaluate_images(10))
