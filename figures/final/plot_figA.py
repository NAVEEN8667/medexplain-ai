"""
plot_figA.py - Generates Figure A: Publication Architecture Diagram
Built ONLY from modules existing in code/backend/ and code/frontend/.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

MODULE_MAPPING = {
    "Document Upload Route": ["code/backend/routes/upload.py", "code/backend/routes/analyze.py"],
    "PyMuPDF Digital PDF Extraction": ["code/backend/agents/parser_agent.py"],
    "EasyOCR Scanned & Image OCR": ["code/backend/agents/ocr_agent.py"],
    "Text Cleaning & 12k Clamp": ["code/backend/agents/simplification_agent.py"],
    "Medical Entity Enrichment": ["code/backend/agents/medical_entity_agent.py"],
    "Tier 1: Gemini 2.5 Flash": ["code/backend/services/gemini_service.py"],
    "Tier 2: Groq Qwen": ["code/backend/services/groq_service.py"],
    "Tier 3: Groq GPT-OSS 120b": ["code/backend/services/groq_service.py"],
    "JSON Validation & Repair": ["code/backend/utils/json_utils.py"],
    "Lab Range Validator": ["code/backend/services/range_validator.py"],
    "SafetyAgent Grounding": ["code/backend/agents/safety_agent.py"],
    "Single Retry Loop": ["code/backend/agents/response_agent.py"],
    "Results UI": ["code/frontend/src/pages/ResultsPage.jsx"],
}

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = REPO_ROOT / "figures" / "final"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = OUTPUT_DIR / "FigA_Architecture.png"

def verify_modules():
    print("Verifying module files exist:")
    all_ok = True
    for box, files in MODULE_MAPPING.items():
        for f in files:
            full_path = REPO_ROOT / f
            exists = full_path.exists()
            print(f"  [{'OK' if exists else 'MISSING'}] {box} -> {f}")
            if not exists:
                all_ok = False
    if not all_ok:
        raise FileNotFoundError("One or more required module files are missing!")
    print("All architecture components verified successfully.\n")

def draw_architecture():
    # 7.2 in wide, 9.4 in high
    fig = plt.figure(figsize=(7.2, 9.4), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Styling
    BOX_BORDER = "#1E293B"
    FILL_MAIN = "#FFFFFF"
    FILL_CONTAINER = "#F8FAFC"
    TEXT_MAIN = "#0F172A"
    TEXT_MUTED = "#475569"
    ACCENT_LINE = "#1E293B"

    def draw_box(x, y, w, h, title, subtitle="", file_path="", bg=FILL_MAIN, border=BOX_BORDER, lw=1.1, radius=1.0, title_size=8.2, sub_size=6.6, file_size=6.0):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            facecolor=bg, edgecolor=border, linewidth=lw
        )
        ax.add_patch(rect)
        cy = y + h / 2.0
        if file_path and subtitle:
            ax.text(x + w/2.0, cy + h*0.25, title, ha='center', va='center', fontsize=title_size, fontweight='bold', color=TEXT_MAIN)
            ax.text(x + w/2.0, cy - h*0.03, subtitle, ha='center', va='center', fontsize=sub_size, color=TEXT_MUTED)
            ax.text(x + w/2.0, cy - h*0.29, f"[{file_path}]", ha='center', va='center', fontsize=file_size, family='monospace', color="#334155")
        elif subtitle:
            ax.text(x + w/2.0, cy + h*0.18, title, ha='center', va='center', fontsize=title_size, fontweight='bold', color=TEXT_MAIN)
            ax.text(x + w/2.0, cy - h*0.18, subtitle, ha='center', va='center', fontsize=sub_size, color=TEXT_MUTED)
        elif file_path:
            ax.text(x + w/2.0, cy + h*0.18, title, ha='center', va='center', fontsize=title_size, fontweight='bold', color=TEXT_MAIN)
            ax.text(x + w/2.0, cy - h*0.20, f"[{file_path}]", ha='center', va='center', fontsize=file_size, family='monospace', color="#334155")
        else:
            ax.text(x + w/2.0, cy, title, ha='center', va='center', fontsize=title_size, fontweight='bold', color=TEXT_MAIN)

    def draw_arrow(x1, y1, x2, y2, label="", label_y_offset=1.0, ls="-", color=ACCENT_LINE, lw=1.2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, mutation_scale=10)
        )
        if label:
            ax.text((x1 + x2)/2.0, (y1 + y2)/2.0 + label_y_offset, label, ha='center', va='center', fontsize=6.0, color=TEXT_MUTED, fontweight='bold', backgroundcolor='white')

    # Main Title
    ax.text(50, 98.2, "Figure A: System Architecture and Resilient Inference Cascade", ha='center', va='center', fontsize=11.5, fontweight='bold', color=TEXT_MAIN)
    ax.text(50, 96.6, "End-to-end medical document analysis pipeline with multi-tier failover and deterministic safety grounding", ha='center', va='center', fontsize=7.6, color=TEXT_MUTED)

    # 1. Document Upload
    draw_box(16, 89.6, 68, 5.2, "1. Document Ingestion (PDF / Image Upload)", "FastAPI multipart upload & MIME validation", "code/backend/routes/upload.py, routes/analyze.py")
    draw_arrow(50, 89.6, 50, 87.0)

    # 2. Text Extraction Subsystem Container
    rect_ocr = patches.FancyBboxPatch((6, 69.5), 88, 17.5, boxstyle="round,pad=0,rounding_size=1.5", facecolor=FILL_CONTAINER, edgecolor="#94A3B8", linewidth=1.0, ls="--")
    ax.add_patch(rect_ocr)
    ax.text(8.0, 85.8, "2. Text Extraction Subsystem (Format-Adaptive)", fontsize=8.0, fontweight='bold', color="#1E293B")

    draw_box(11.0, 70.8, 36.0, 12.0, "Digital PDF Engine", "Direct text stream extraction\n(zero rendering overhead)", "agents/parser_agent.py\n(PyMuPDF)", lw=1.0)
    draw_box(53.0, 70.8, 36.0, 12.0, "Scanned PDF / Image", "Line bounding boxes & text\n(heuristic table ordering)", "agents/ocr_agent.py\n(EasyOCR)", lw=1.0)

    # Clean internal branching from top of container without intersecting title
    ax.plot([29.0, 71.0], [84.0, 84.0], color=ACCENT_LINE, lw=1.1)
    draw_arrow(50, 89.6, 50, 84.0)
    draw_arrow(29.0, 84.0, 29.0, 82.8)
    draw_arrow(71.0, 84.0, 71.0, 82.8)

    # Out of OCR container
    draw_arrow(50, 69.5, 50, 66.2)

    # 3. Text Cleaning & Normalization (12k clamp)
    draw_box(16, 61.0, 68, 5.2, "3. Text Cleaning & Normalization", "Regex whitespace collapse, header stripping, clamp to 12,000 characters", "code/backend/agents/simplification_agent.py")
    draw_arrow(50, 61.0, 50, 57.8)

    # 4. Medical Entity Enrichment
    draw_box(16, 52.6, 68, 5.2, "4. Medical Entity Enrichment", "Abbreviation expansion, clinical terms, and lab test candidate tagging", "code/backend/agents/medical_entity_agent.py")
    draw_arrow(50, 52.6, 50, 49.2)

    # 5. Multi-Tier LLM Cascade Container
    rect_llm = patches.FancyBboxPatch((6, 29.8), 88, 19.4, boxstyle="round,pad=0,rounding_size=1.5", facecolor=FILL_CONTAINER, edgecolor="#94A3B8", linewidth=1.0, ls="--")
    ax.add_patch(rect_llm)
    ax.text(8.0, 47.6, "5. Multi-Tier Resilient LLM Inference Cascade", fontsize=8.0, fontweight='bold', color="#1E293B")

    # Three tier boxes with width=24 and clean compact titles
    draw_box(8.5, 31.2, 24.0, 13.8, "Tier 1: Primary", "gemini-2.5-flash\n(High throughput, free tier)", "services/gemini_service.py", lw=1.0)
    draw_box(38.0, 31.2, 24.0, 13.8, "Tier 2: Fast Fallback", "Qwen 27B\n(Groq hosted)", "services/groq_service.py", lw=1.0)
    draw_box(67.5, 31.2, 24.0, 13.8, "Tier 3: Reasoning", "openai/gpt-oss-120b\n(Groq deep reasoning)", "services/groq_service.py", lw=1.0)

    # Failover arrows neatly in the 5.5-unit gaps
    draw_arrow(32.5, 38.1, 38.0, 38.1, lw=1.3)
    ax.text(35.25, 40.5, "Failover\n(503/429)", ha='center', va='bottom', fontsize=5.8, fontweight='bold', color="#B91C1C", backgroundcolor='white')

    draw_arrow(62.0, 38.1, 67.5, 38.1, lw=1.3)
    ax.text(64.75, 40.5, "Failover\n(404/503)", ha='center', va='bottom', fontsize=5.8, fontweight='bold', color="#B91C1C", backgroundcolor='white')

    # Output lines converging to JSON validation
    draw_arrow(20.5, 31.2, 20.5, 27.2)
    draw_arrow(50.0, 31.2, 50.0, 27.2)
    draw_arrow(79.5, 31.2, 79.5, 27.2)
    ax.plot([20.5, 79.5], [27.2, 27.2], color=ACCENT_LINE, lw=1.1)
    draw_arrow(50.0, 27.2, 50.0, 25.2)

    # 6. JSON Schema Validation & Parser Repair
    draw_box(16, 20.0, 68, 5.2, "6. JSON Schema Validation & Parser Repair", "Markdown fence stripping, trailing comma repair, Pydantic schema validation", "code/backend/utils/json_utils.py")
    draw_arrow(50, 20.0, 50, 17.0)

    # 7 & 8: Range Validator and SafetyAgent Grounding
    draw_box(8.5, 10.8, 39, 6.2, "7. Rule-Based Range Validator", "Deterministic clinical reference bounds\nFlags low / normal / high values", "code/backend/services/range_validator.py")
    draw_box(52.5, 10.8, 39, 6.2, "8. SafetyAgent Grounding Verification", "Validates numbers, tests & diagnoses\nPrevents ungrounded hallucinations", "code/backend/agents/safety_agent.py")

    draw_arrow(30.0, 17.0, 28.0, 17.0)
    draw_arrow(70.0, 17.0, 72.0, 17.0)

    # 9. Targeted Single Retry Loop (ResponseAgent)
    ax.annotate(
        "", xy=(91.5, 38.1), xytext=(91.5, 13.9),
        arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.3, ls="--",
                        connectionstyle="arc3,rad=-0.28", mutation_scale=10)
    )
    ax.text(95.2, 25.5, "Single Retry Loop\n(on unsupported diagnosis)\n[agents/response_agent.py]", 
            ha='center', va='center', fontsize=5.8, color="#991B1B", fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.8))

    # Converge down to 10. Results UI
    draw_arrow(28.0, 10.8, 42.0, 6.8)
    draw_arrow(72.0, 10.8, 58.0, 6.8)

    # 10. Results UI
    draw_box(16, 2.0, 68, 4.8, "10. Patient-Centered Results Presentation UI", "Interactive verified summary, color-coded lab ranges, simplified medications", "code/frontend/src/pages/ResultsPage.jsx")

    # In-image Footnote
    ax.text(1.5, 0.45, "Footnote: Architecture built exclusively from active modules in code/backend/ and code/frontend/. No conversational assistant/chatbot included. N/A (structural specification).",
            ha='left', va='center', fontsize=6.2, style='italic', color="#475569")

    plt.savefig(OUT_PNG, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Generated Figure A: {OUT_PNG}")

if __name__ == "__main__":
    verify_modules()
    draw_architecture()
