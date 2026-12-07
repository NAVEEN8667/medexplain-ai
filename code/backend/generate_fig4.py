import os
import matplotlib.pyplot as plt
import numpy as np

# Exact per-image latency measurements (in seconds)
data = [
    {"doc": "D1", "ocr": 40.24, "gemini": 13.95},
    {"doc": "D2", "ocr": 49.10, "gemini": 11.91},
    {"doc": "D3", "ocr": 51.99, "gemini": 15.01},
    {"doc": "D4", "ocr": 30.23, "gemini": 26.30},
    {"doc": "D5", "ocr": 51.94, "gemini": 14.00},
    {"doc": "D6", "ocr": 31.66, "gemini": 20.07},
    {"doc": "D7", "ocr": 49.15, "gemini": 19.76},
    {"doc": "D8", "ocr": 25.72, "gemini": 14.17},
    {"doc": "D9", "ocr": 50.87, "gemini": 19.07},
    {"doc": "D10", "ocr": 34.80, "gemini": 10.66},
]

docs = [d["doc"] for d in data]
ocr_times = [d["ocr"] for d in data]
gemini_times = [d["gemini"] for d in data]

# Plot formatting for IEEE Publication Standard
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

x = np.arange(len(docs))
width = 0.55

# Color Palette: Clean professional publication colors
color_ocr = '#2B4C7E'      # Deep Navy / Steel Blue
color_gemini = '#E67E22'   # Warm Amber / Coral Orange

rects1 = ax.bar(x, ocr_times, width, label='EasyOCR Extraction Time', color=color_ocr, edgecolor='black', linewidth=0.8)
rects2 = ax.bar(x, gemini_times, width, bottom=ocr_times, label='Tier-1 Gemini Inference Time', color=color_gemini, edgecolor='black', linewidth=0.8)

# Axis labels & Grid
ax.set_ylabel('Time (seconds)', fontsize=12, fontweight='bold')
ax.set_xlabel('Document Sample', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(docs, fontsize=11, fontweight='bold')
ax.set_ylim(0, 80)
ax.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
ax.set_axisbelow(True)

# Add text annotations inside bars for detailed readout
for i in range(len(docs)):
    # OCR time annotation
    ocr_val = ocr_times[i]
    gem_val = gemini_times[i]
    total_val = ocr_val + gem_val
    
    ax.text(x[i], ocr_val / 2, f"{ocr_val:.1f}s", ha='center', va='center', color='white', fontsize=9, fontweight='bold')
    ax.text(x[i], ocr_val + (gem_val / 2), f"{gem_val:.1f}s", ha='center', va='center', color='white', fontsize=9, fontweight='bold')
    ax.text(x[i], total_val + 1.5, f"{total_val:.1f}s", ha='center', va='bottom', color='black', fontsize=9.5, fontweight='bold')

# Legend
ax.legend(loc='upper right', frameon=True, framealpha=0.9, edgecolor='gray', fontsize=11)

# IEEE Figure Caption at the bottom
caption_text = "Fig. 4. Processing latency of 10 noisy scanned discharge-summary images, showing EasyOCR extraction time and Tier-1 Gemini inference time for each document."
plt.figtext(0.5, 0.02, caption_text, wrap=True, horizontalalignment='center', fontsize=11, fontweight='bold', style='italic')

plt.tight_layout()
plt.subplots_adjust(bottom=0.15)

output_dir = r"d:\edu\finalyr\naveen\testing"
fig4_path = os.path.join(output_dir, "fig4_processing_latency.png")
eval_path = os.path.join(output_dir, "evaluation_result.png")

plt.savefig(fig4_path, dpi=300, bbox_inches='tight')
plt.savefig(eval_path, dpi=300, bbox_inches='tight')

print(f"Chart successfully saved to:\n  - {fig4_path}\n  - {eval_path}")
