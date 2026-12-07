"""
plot_fig4.py - Generates Figure 4: Latency Analysis
Reads strictly from:
- testing/measured/ocr_repeat.csv
- testing/measured/ocr_repeat_summary.json
- testing/measured/latency_readability.csv
"""

import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MEASURED_DIR = REPO_ROOT / "testing" / "measured"
FINAL_DIR = REPO_ROOT / "figures" / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FINAL_DIR / "Fig4_Latency.png"

def main():
    # 1. Load data
    ocr_repeat_path = MEASURED_DIR / "ocr_repeat.csv"
    summary_path = MEASURED_DIR / "ocr_repeat_summary.json"
    latency_path = MEASURED_DIR / "latency_readability.csv"

    df_repeat = pd.read_csv(ocr_repeat_path)
    with open(summary_path, "r", encoding="utf-8") as f:
        ocr_summary = json.load(f)
    df_lat = pd.read_csv(latency_path)

    # Validate row counts
    assert len(df_repeat) == 30, f"Expected 30 repeat rows, got {len(df_repeat)}"
    assert len(df_lat) == 30, f"Expected 30 latency rows, got {len(df_lat)}"

    reader_load_s = float(ocr_summary["reader_load_time_seconds"]) # 4.733s
    repeat_seconds = df_repeat["seconds"].values
    rep_med = float(np.median(repeat_seconds))
    rep_q25 = float(np.percentile(repeat_seconds, 25))
    rep_q75 = float(np.percentile(repeat_seconds, 75))
    rep_iqr = rep_q75 - rep_q25

    # End-to-end data
    ocr_e2e = df_lat["ocr_s"].values
    gemini_lat = df_lat[df_lat["tier"] == "gemini"]["llm_s"].values
    gpt_lat = df_lat[df_lat["tier"] == "gpt-oss"]["llm_s"].values

    assert len(gemini_lat) == 14, f"Expected 14 gemini runs, got {len(gemini_lat)}"
    assert len(gpt_lat) == 16, f"Expected 16 gpt-oss runs, got {len(gpt_lat)}"

    # Set up figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.8), dpi=300, gridspec_kw={'width_ratios': [1, 2.1]})

    # Global font styling
    plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
    plt.rcParams['font.size'] = 8.5

    # -------------------------------------------------------------------------
    # Panel (a): Controlled OCR Time (Strip Plot, N=30)
    # -------------------------------------------------------------------------
    np.random.seed(42)
    jitter = np.random.normal(0, 0.04, size=len(repeat_seconds))
    x_pos = 1.0 + jitter

    # Strip points
    ax1.scatter(x_pos, repeat_seconds, color="#334155", alpha=0.75, s=28, edgecolors="#0F172A", zorder=3)

    # Median and IQR lines
    ax1.hlines(rep_med, 0.75, 1.25, color="#DC2626", linestyle="-", linewidth=2.0, zorder=4)
    ax1.hlines([rep_q25, rep_q75], 0.82, 1.18, color="#DC2626", linestyle=":", linewidth=1.2, zorder=4)

    # Reader load line & annotation (placed at bottom)
    ax1.axhline(reader_load_s, color="#2563EB", linestyle="--", linewidth=1.5, zorder=2)
    ax1.text(
        0.98, reader_load_s - 1.5,
        f"One-time Reader Init: {reader_load_s:.2f} s",
        ha='center', va='top', fontsize=6.8, fontweight='bold', color="#1D4ED8",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#EFF6FF", edgecolor="#BFDBFE", lw=0.6)
    )

    # Median text callout
    ax1.text(
        1.30, rep_med,
        f"Median: {rep_med:.1f} s\nIQR: {rep_iqr:.1f} s",
        ha='left', va='center', fontsize=7.2, fontweight='bold', color="#991B1B"
    )

    ax1.set_xlim(0.65, 1.80)
    ax1.set_ylim(0, 62)
    ax1.set_xticks([1.0])
    ax1.set_xticklabels(["Controlled OCR\n(30 Trials / 10 Docs)"], fontsize=8.0, fontweight='bold')
    ax1.set_ylabel("Execution Time (seconds)", fontsize=8.5, fontweight='bold', color="#0F172A")
    ax1.set_title("(a) Controlled OCR Benchmark", fontsize=9.2, fontweight='bold', pad=8, color="#0F172A")
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.set_axisbelow(True)

    # -------------------------------------------------------------------------
    # Panel (b): End-to-End Run (N=30): Box + Points for OCR and LLM by Tier
    # -------------------------------------------------------------------------
    box_data = [ocr_e2e, gemini_lat, gpt_lat]
    positions = [1.0, 2.0, 3.0]
    labels = [
        f"EasyOCR\n(N=30)",
        f"Gemini 2.5 Flash\n(n={len(gemini_lat)})",
        f"GPT-OSS 120b\n(n={len(gpt_lat)})"
    ]

    # Draw boxplots
    bp = ax2.boxplot(
        box_data, positions=positions, widths=0.45,
        patch_artist=True, showmeans=False, showfliers=False,
        medianprops=dict(color="#0F172A", linewidth=2.0),
        boxprops=dict(facecolor="#F1F5F9", edgecolor="#334155", linewidth=1.2),
        whiskerprops=dict(color="#334155", linewidth=1.1, linestyle="--"),
        capprops=dict(color="#334155", linewidth=1.1)
    )

    # Color boxes differently
    colors = ["#E2E8F0", "#DBEAFE", "#EDE9FE"]
    for patch, c in zip(bp['boxes'], colors):
        patch.set_facecolor(c)

    # Overlay jittered points
    np.random.seed(42)
    point_colors = ["#475569", "#1D4ED8", "#6D28D9"]
    for i, (vals, col) in enumerate(zip(box_data, point_colors)):
        jit = np.random.normal(0, 0.05, size=len(vals))
        ax2.scatter(
            positions[i] + jit, vals,
            color=col, alpha=0.8, s=26, edgecolors="#0F172A", linewidths=0.5, zorder=3
        )

        # Calculate and annotate Median and IQR at the top
        med = float(np.median(vals))
        q25 = float(np.percentile(vals, 25))
        q75 = float(np.percentile(vals, 75))
        iqr = q75 - q25

        ax2.text(
            positions[i], 58.0,
            f"Med: {med:.1f} s\nIQR: {iqr:.1f} s",
            ha='center', va='top', fontsize=7.0, fontweight='bold', color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=0.6)
        )

    ax2.set_xlim(0.4, 3.6)
    ax2.set_ylim(0, 64)
    ax2.set_xticks(positions)
    ax2.set_xticklabels(labels, fontsize=8.0, fontweight='bold')
    ax2.set_ylabel("Latency (seconds)", fontsize=8.5, fontweight='bold', color="#0F172A")
    ax2.set_title("(b) End-to-End Pipeline Latency by Stage & Model Tier", fontsize=9.2, fontweight='bold', pad=8, color="#0F172A")
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.set_axisbelow(True)

    # Footnote inside figure
    fig.text(
        0.02, 0.015,
        "Footnote: N=30 repeat trials in (a) from testing/measured/ocr_repeat.csv; N=30 pipeline runs in (b) from testing/measured/latency_readability.csv.\nMetrics reported as Median (IQR). Evaluated on shared laptop CPU (Intel i5-13420H, no GPU) with free-tier Gemini API.",
        ha='left', va='bottom', fontsize=6.2, style='italic', color="#475569"
    )

    plt.tight_layout(rect=[0, 0.06, 1, 0.98])
    plt.savefig(OUT_PNG, dpi=300, facecolor='white')
    plt.close()
    print(f"Generated Figure 4: {OUT_PNG}")

if __name__ == "__main__":
    main()
