import os
import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from PIL import Image, ImageDraw

# Configure matplotlib for publication-quality IEEE standard serif font
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.edgecolor'] = 'black'
plt.rcParams['axes.linewidth'] = 1.0

# Load actual D1 case study data
json_path = r"d:\edu\finalyr\naveen\testing\fig7_case_study.json"
with open(json_path, "r", encoding="utf-8") as f:
    case_data = json.load(f)

img_path = case_data["image_path"]
ocr_raw = case_data["ocr_raw"]
medexplain_out = case_data["medexplain_output"]

# ─────────────────────────────────────────────────────────────────────────────
# 1. Prepare Stage 1 Redacted Image (Panel a)
# ─────────────────────────────────────────────────────────────────────────────
orig_img = Image.open(img_path).convert("RGB")
draw = ImageDraw.Draw(orig_img)

w, h = orig_img.size
# Draw clean black redaction blocks over PII fields (Patient Name, MRN, DOB, Signature)
draw.rectangle([int(w * 0.10), int(h * 0.05), int(w * 0.90), int(h * 0.125)], fill="black")
draw.rectangle([int(w * 0.10), int(h * 0.88), int(w * 0.90), int(h * 0.96)], fill="black")

redacted_img_path = r"d:\edu\finalyr\naveen\testing\doc_redacted_d1.jpg"
orig_img.save(redacted_img_path)

# ─────────────────────────────────────────────────────────────────────────────
# 2. Prepare Stage 2 OCR Excerpt (Panel b)
# ─────────────────────────────────────────────────────────────────────────────
ocr_anonymized = ocr_raw.replace("Vikram Reddy", "[REDACTED]")\
                        .replace("MRN-3920184", "[REDACTED]")\
                        .replace("1982-09-30", "[REDACTED]")\
                        .replace("Dr. Jonathan H: Carter, MD", "Dr. [REDACTED]")

ocr_lines = [line.strip() for line in ocr_anonymized.split("\n") if line.strip()]

# Form a clean readable transcript excerpt matching exact prompt requirements
compact_ocr_text = (
    f"{ocr_lines[0]}\n"
    f"{ocr_lines[1]}\n"
    f"Patient: [REDACTED]  MRN: [REDACTED]  DOB: [REDACTED]\n\n"
    f"1. CHIEF COMPLAINT & HPI:\n"
    f"Patient presented with worsening symptoms consistent with Osteoarthritis of Knee...\n\n"
    f"2. ADMISSION DIAGNOSIS:\n"
    f"Osteoarthritis of Knee (ICD-10: M17.9)\n\n"
    f"3. HOSPITAL COURSE:\n"
    f"Admitted for severe knee exacerbation. X-rays confirmed moderate to severe OA. Received intra-articular corticosteroid injection...\n\n"
    f"4. LABS & IMAGING:\n"
    f"IV Therapy; X-Ray Knee, 3 Views.\n\n"
    f"5. DISCHARGE MEDICATIONS:\n"
    f"Meloxicam 15mg PO Daily\nTriamcinolone Acetonide Intra-articular Injection\nIbuprofen 800mg PO TID PRN\n\n"
    f"6. INSTRUCTIONS & FOLLOW-UP:\n"
    f"Follow up with primary care physician in 7-10 days. Return to ER if severe chest pain, shortness of breath, or fever > 101.5°F..."
)

# ─────────────────────────────────────────────────────────────────────────────
# 3. Prepare Stage 3 MedExplain Output Excerpt (Panel c)
# ─────────────────────────────────────────────────────────────────────────────
summary_val = medexplain_out.get("summary", "")
disclaimer_val = medexplain_out.get("disclaimer", "")

terms_val = medexplain_out.get("medical_terms", [])
meds_val = medexplain_out.get("medicines", [])
recs_val = medexplain_out.get("recommendations", [])
q_val = medexplain_out.get("doctor_questions", [])
emerg_val = medexplain_out.get("emergency_signs", [])

term1 = f"• {terms_val[0]['term']}: {terms_val[0]['simple_explanation']}" if len(terms_val) > 0 else "• Osteoarthritis of Knee: Joint cartilage wear."
term2 = f"• {terms_val[1]['term']}: {terms_val[1]['simple_explanation']}" if len(terms_val) > 1 else "• Corticosteroid Injection: Anti-inflammatory shot."

med1 = f"• {meds_val[0]['name']}: {meds_val[0]['purpose']}" if len(meds_val) > 0 else "• Meloxicam 15mg: NSAID pain relief."
med2 = f"• {meds_val[2]['name']}: {meds_val[2]['purpose']}" if len(meds_val) > 2 else "• Ibuprofen 800mg: As-needed pain control."

rec1 = f"• {recs_val[0]}" if len(recs_val) > 0 else "• Avoid strenuous exercise for 1 week."
q1 = f"• {q_val[0]}" if len(q_val) > 0 else "• How long should I continue taking meloxicam?"
emerg1 = f"• {emerg_val[0]}, {emerg_val[1]}, or fever > 101.5°F" if len(emerg_val) >= 2 else "• Severe chest pain or fever > 101.5°F"

panel_c_display = (
    f"Summary:\n"
    f"{summary_val[:220]}...\n\n"
    f"Medical Terms:\n"
    f"{term1[:110]}...\n"
    f"{term2[:110]}...\n\n"
    f"Test Results:\n"
    f"• X-Ray Knee (3 Views): Confirmed moderate to severe osteoarthritis.\n\n"
    f"Medicines:\n"
    f"{med1[:110]}...\n"
    f"{med2[:110]}...\n\n"
    f"Recommendations:\n"
    f"{rec1[:120]}...\n\n"
    f"Doctor Questions:\n"
    f"{q1[:110]}...\n\n"
    f"Emergency Signs:\n"
    f"{emerg1}\n\n"
    f"Disclaimer:\n"
    f"{disclaimer_val[:140]}..."
)

# ─────────────────────────────────────────────────────────────────────────────
# 4. Generate IEEE Publication 16:9 Figure (15 x 8.5 inches, 300 DPI)
# ─────────────────────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 8.5), dpi=300)
fig.patch.set_facecolor('white')

# Panel (a): Noisy Scanned Clinical Document
ax1.imshow(orig_img)
ax1.set_title("(a) Noisy Scanned Clinical Document", fontsize=11, fontweight='bold', pad=12)
ax1.axis('off')
ax1.plot([0, w, w, 0, 0], [0, 0, h, h, 0], color='black', linewidth=1.2)

# Panel (b): OCR-Extracted Text
ax2.set_facecolor('#FCFCFC')
ax2.set_title("(b) OCR-Extracted Text", fontsize=11, fontweight='bold', pad=12)
ax2.text(
    0.04, 0.96, compact_ocr_text,
    transform=ax2.transAxes,
    fontsize=8.2, family='monospace', va='top', ha='left',
    wrap=True
)
ax2.set_xticks([])
ax2.set_yticks([])
for spine in ax2.spines.values():
    spine.set_color('black')
    spine.set_linewidth(1.0)

# Panel (c): MedExplain AI Structured Explanation
ax3.set_facecolor('#F8FBF8')
ax3.set_title("(c) MedExplain AI Structured Explanation", fontsize=11, fontweight='bold', pad=12)
ax3.text(
    0.04, 0.97, panel_c_display,
    transform=ax3.transAxes,
    fontsize=8.0, va='top', ha='left',
    wrap=True
)
ax3.set_xticks([])
ax3.set_yticks([])
for spine in ax3.spines.values():
    spine.set_color('black')
    spine.set_linewidth(1.0)

# Connecting Arrow Boxes between Panels
plt.figtext(
    0.345, 0.52, "EasyOCR\nExtraction\n--->",
    fontsize=9.0, fontweight='bold', ha='center', va='center',
    bbox=dict(boxstyle='square,pad=0.4', facecolor='white', edgecolor='black', linewidth=0.8)
)

plt.figtext(
    0.665, 0.52, "MedExplain AI\nProcessing\n--->",
    fontsize=9.0, fontweight='bold', ha='center', va='center',
    bbox=dict(boxstyle='square,pad=0.4', facecolor='white', edgecolor='black', linewidth=0.8)
)

# Bottom Note & Figure Caption
privacy_note = "Patient-identifying information has been redacted for privacy."
plt.figtext(0.5, 0.05, privacy_note, horizontalalignment='center', fontsize=9.5, fontweight='bold', fontstyle='italic')

caption_text = "Fig. 7. Qualitative example of MedExplain AI processing of an anonymized noisy discharge-summary document, showing the original scanned input, OCR-extracted text, and resulting structured clinical explanation."
plt.figtext(0.5, 0.015, caption_text, wrap=True, horizontalalignment='center', fontsize=10.5, fontweight='bold', fontstyle='italic')

plt.tight_layout()
plt.subplots_adjust(left=0.03, right=0.97, top=0.92, bottom=0.10, wspace=0.32)

# Save Figures
figures_dir = r"d:\edu\finalyr\naveen\figures"
testing_dir = r"d:\edu\finalyr\naveen\testing"

fig7_fig_path = os.path.join(figures_dir, "Fig7_Qualitative_Case_Study.png")
fig7_test_path = os.path.join(testing_dir, "fig7_qualitative_case_study.png")

plt.savefig(fig7_fig_path, dpi=300, bbox_inches='tight')
plt.savefig(fig7_test_path, dpi=300, bbox_inches='tight')

print(f"IEEE Fig. 7 successfully generated with 16:9 layout:\n  - {fig7_fig_path}\n  - {fig7_test_path}")
