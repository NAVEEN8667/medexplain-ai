"""
generate_fig6_real.py – Generate Figure 6 from real empirical measurements.
Reads testing/measured/latency_readability.csv and saves to figures/ and testing/.
"""

import os
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

BACKEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_DIR.parent.parent
CSV_PATH = REPO_ROOT / "testing" / "measured" / "latency_readability.csv"
FIGURES_DIR = REPO_ROOT / "figures"
TESTING_DIR = REPO_ROOT / "testing"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TESTING_DIR.mkdir(parents=True, exist_ok=True)

def generate():
    if not CSV_PATH.exists():
        print(f"Error: {CSV_PATH} not found. Run measure_real.py first.")
        return

    data = []
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if not r.get("error") and r.get("fkgl_orig") and r.get("fkgl_ai"):
                try:
                    data.append({
                        "filename": r["filename"],
                        "fkgl_orig": float(r["fkgl_orig"]),
                        "fkgl_ai": float(r["fkgl_ai"]),
                        "fres_orig": float(r["fres_orig"]),
                        "fres_ai": float(r["fres_ai"]),
                    })
                except ValueError:
                    continue

    if not data:
        print("No valid rows found in CSV.")
        return

    n_docs = len(data)

    # Configure matplotlib for publication-quality IEEE standard font
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
    plt.rcParams['mathtext.fontset'] = 'stix'
    plt.rcParams['axes.edgecolor'] = 'black'
    plt.rcParams['axes.linewidth'] = 1.0

    mean_fkgl_orig = float(np.mean([d["fkgl_orig"] for d in data]))
    mean_fkgl_ai = float(np.mean([d["fkgl_ai"] for d in data]))
    mean_fres_orig = float(np.mean([d["fres_orig"] for d in data]))
    mean_fres_ai = float(np.mean([d["fres_ai"] for d in data]))

    labels = [f"D{i+1}" for i in range(n_docs)] + ["Mean"]
    fkgl_orig = [d["fkgl_orig"] for d in data] + [mean_fkgl_orig]
    fkgl_ai = [d["fkgl_ai"] for d in data] + [mean_fkgl_ai]

    fres_orig = [d["fres_orig"] for d in data] + [mean_fres_orig]
    fres_ai = [d["fres_ai"] for d in data] + [mean_fres_ai]

    color_orig = '#2B4C7E'  # Dark Steel Blue (Original Clinical Text)
    color_ai = '#2E7D32'    # Forest Green (MedExplain AI Output)

    x = np.arange(len(labels))
    width = 0.38

    fig_w = max(12, n_docs * 0.48)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_w, 5.0), dpi=300)
    fig.patch.set_facecolor('white')

    # ── PANEL (a): FKGL ──
    rects1_a = ax1.bar(x - width/2, fkgl_orig, width, label='Original Clinical Text (OCR)', color=color_orig, edgecolor='black', linewidth=0.8, zorder=3)
    rects2_a = ax1.bar(x + width/2, fkgl_ai, width, label='MedExplain AI Output', color=color_ai, edgecolor='black', linewidth=0.8, zorder=3)

    ax1.axvline(x=len(labels) - 1.5, color='black', linestyle=':', linewidth=1.0, alpha=0.7)

    ax1.set_title('(a) Flesch–Kincaid Grade Level (FKGL)', fontsize=11, fontweight='bold', pad=10)
    ax1.set_ylabel('Grade Level', fontsize=10, fontweight='bold')
    ax1.set_xlabel('Document Sample', fontsize=10, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8 if n_docs > 15 else 9, fontweight='bold')
    max_fkgl = max(max(fkgl_orig), max(fkgl_ai), 20)
    ax1.set_ylim(0, max_fkgl * 1.15)
    ax1.grid(axis='y', linestyle='--', alpha=0.4, zorder=0)
    ax1.set_axisbelow(True)
    ax1.legend(loc='upper right', fontsize=8, frameon=True, edgecolor='black', framealpha=0.95)

    for i in range(len(labels)):
        ax1.text(x[i] - width/2, fkgl_orig[i] + 0.3, f"{fkgl_orig[i]:.1f}", ha='center', va='bottom', fontsize=6 if n_docs > 15 else 7, fontweight='bold', color=color_orig)
        ax1.text(x[i] + width/2, fkgl_ai[i] + 0.3, f"{fkgl_ai[i]:.1f}", ha='center', va='bottom', fontsize=6 if n_docs > 15 else 7, fontweight='bold', color=color_ai)

    # ── PANEL (b): FRES ──
    rects1_b = ax2.bar(x - width/2, fres_orig, width, label='Original Clinical Text (OCR)', color=color_orig, edgecolor='black', linewidth=0.8, zorder=3)
    rects2_b = ax2.bar(x + width/2, fres_ai, width, label='MedExplain AI Output', color=color_ai, edgecolor='black', linewidth=0.8, zorder=3)

    ax2.axvline(x=len(labels) - 1.5, color='black', linestyle=':', linewidth=1.0, alpha=0.7)

    ax2.set_title('(b) Flesch Reading Ease Score (FRES)', fontsize=11, fontweight='bold', pad=10)
    ax2.set_ylabel('Reading Ease Score', fontsize=10, fontweight='bold')
    ax2.set_xlabel('Document Sample', fontsize=10, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8 if n_docs > 15 else 9, fontweight='bold')
    min_fres = min(min(fres_orig), min(fres_ai), 0)
    max_fres = max(max(fres_orig), max(fres_ai), 100)
    ax2.set_ylim(min(0, min_fres - 5), max(100, max_fres * 1.12))
    ax2.grid(axis='y', linestyle='--', alpha=0.4, zorder=0)
    ax2.set_axisbelow(True)
    ax2.legend(loc='upper left', fontsize=8, frameon=True, edgecolor='black', framealpha=0.95)

    for i in range(len(labels)):
        ax2.text(x[i] - width/2, fres_orig[i] + 1.2, f"{fres_orig[i]:.0f}", ha='center', va='bottom', fontsize=6 if n_docs > 15 else 7, fontweight='bold', color=color_orig)
        ax2.text(x[i] + width/2, fres_ai[i] + 1.2, f"{fres_ai[i]:.0f}", ha='center', va='bottom', fontsize=6 if n_docs > 15 else 7, fontweight='bold', color=color_ai)

    caption_text = f"Fig. 6. Readability comparison across {n_docs} discharge-summary images between original OCR clinical text and MedExplain AI generated explanations using FKGL and FRES."
    plt.figtext(0.5, 0.01, caption_text, wrap=True, horizontalalignment='center', fontsize=9.5, fontweight='bold', fontstyle='italic')

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.17)

    fig6_fig_path = FIGURES_DIR / "Fig6_Readability_Comparison.png"
    fig6_test_path = TESTING_DIR / "fig6_readability_comparison.png"

    plt.savefig(fig6_fig_path, dpi=300, bbox_inches='tight')
    plt.savefig(fig6_test_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Fig 6 successfully saved to:\n  - {fig6_fig_path}\n  - {fig6_test_path}")

if __name__ == "__main__":
    generate()
