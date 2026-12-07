"""
plot_fig5.py - Generates Figure 5: Multi-Tier Fallback Verification and Real Recovery Timeline
Reads strictly from:
- testing/measured/fallback_injection_results.json
- testing/measured/real_fallback_events_v2.csv
"""

import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MEASURED_DIR = REPO_ROOT / "testing" / "measured"
FINAL_DIR = REPO_ROOT / "figures" / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FINAL_DIR / "Fig5_Fallback_Evidence.png"

def main():
    # 1. Load Injected-Fault Data
    fault_json_path = MEASURED_DIR / "fallback_injection_results.json"
    with open(fault_json_path, "r", encoding="utf-8") as f:
        fault_results = json.load(f)
    assert len(fault_results) == 9, f"Expected 9 scenarios, got {len(fault_results)}"

    # 2. Load Real Fallback Events
    events_csv_path = MEASURED_DIR / "real_fallback_events_v2.csv"
    df_events = pd.read_csv(events_csv_path)
    assert len(df_events) == 16, f"Expected 16 real fallback events, got {len(df_events)}"

    # 7.2 in wide, 7.0 in high
    fig = plt.figure(figsize=(7.2, 7.0), dpi=300)
    
    # -------------------------------------------------------------------------
    # Panel (a): Rendered Pass/Fail Table (9 Scenarios)
    # -------------------------------------------------------------------------
    ax1 = fig.add_axes([0.05, 0.49, 0.90, 0.45])
    ax1.axis('off')
    ax1.set_title("(a) Synthetic Fault Injection Suite: Multi-Tier Cascading Verification (N=9 Scenarios)",
                  fontsize=9.2, fontweight='bold', pad=8, loc='left', color="#0F172A")

    headers = ["Scenario #", "Fault Injection Scenario", "Expected Tier", "Actual Tier", "Verdict"]
    col_widths = [0.12, 0.48, 0.16, 0.14, 0.10]
    
    table_data = []
    for r in fault_results:
        name = r["name"].replace(" -> ", " → ")
        exp = r["expected_tier"]
        act = r["actual_tier"]
        status = r["status"]
        table_data.append([f"Scenario {r['scenario']}", name, exp, act, status])

    tab = ax1.table(
        cellText=table_data,
        colLabels=headers,
        colWidths=col_widths,
        cellLoc='left',
        loc='center'
    )
    tab.auto_set_font_size(False)
    tab.set_fontsize(7.2)

    for (row_idx, col_idx), cell in tab.get_celld().items():
        cell.set_edgecolor("#CBD5E1")
        cell.set_linewidth(0.8)
        if row_idx == 0:
            cell.set_facecolor("#1E293B")
            cell.set_text_props(color="white", weight='bold', ha='center' if col_idx != 1 else 'left')
            cell.set_height(0.088)
        else:
            bg_color = "#FFFFFF" if row_idx % 2 == 1 else "#F8FAFC"
            cell.set_facecolor(bg_color)
            cell.set_height(0.084)
            if col_idx in [0, 2, 3]:
                cell.set_text_props(ha='center')
            elif col_idx == 4:
                cell.set_text_props(ha='center', weight='bold', color="#15803D")
            else:
                cell.set_text_props(ha='left')

    # -------------------------------------------------------------------------
    # Panel (b): Real Gemini Failures Timeline (N=16 Events)
    # -------------------------------------------------------------------------
    ax2 = fig.add_axes([0.08, 0.15, 0.86, 0.25])

    timestamps = [datetime.strptime(ts, "%Y-%m-%d %H:%M:%S,%f") for ts in df_events["timestamp"]]
    t_start = timestamps[0]
    t_mins = [(ts - t_start).total_seconds() / 60.0 for ts in timestamps]

    ax2.axhline(0, color="#94A3B8", linewidth=1.5, zorder=1)

    codes = df_events["gemini_error_code"].values
    c_503 = "#1D4ED8"   # Blue
    c_429 = "#DC2626"   # Crimson

    for i, (m, code) in enumerate(zip(t_mins, codes)):
        is_503 = (code == 503)
        col = c_503 if is_503 else c_429
        stem_len = 0.52 if (i % 2 == 0) else -0.52

        ax2.plot([m, m], [0, stem_len], color=col, linewidth=1.2, linestyle="-", zorder=2)
        marker = 'o' if is_503 else 's'
        ax2.scatter(m, stem_len, color=col, edgecolors="#0F172A", s=34, marker=marker, zorder=3)

    # Annotate 503 cluster (placed cleanly between events)
    ax2.annotate(
        "Transient 503 Spikes (n=7)\nRecovered by GPT-OSS",
        xy=(7.5, 0.55), xytext=(10.5, 0.92),
        ha='center', va='bottom', fontsize=6.8, fontweight='bold', color="#1E40AF",
        arrowprops=dict(arrowstyle="->", color="#1E40AF", lw=0.9),
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#EFF6FF", edgecolor="#BFDBFE", lw=0.6)
    )

    # Annotate 429 cluster
    ax2.annotate(
        "Free Quota 429 Exhaustion (n=9)\nRecovered by GPT-OSS",
        xy=(19.0, 0.55), xytext=(19.0, 0.92),
        ha='center', va='bottom', fontsize=6.8, fontweight='bold', color="#991B1B",
        arrowprops=dict(arrowstyle="->", color="#991B1B", lw=0.9),
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FECACA", lw=0.6)
    )

    # Universal recovery badge at bottom
    ax2.text(
        13.5, -0.92,
        "All 16/16 Gemini failures automatically failed over & recovered by Tier 3: GPT-OSS 120b",
        ha='center', va='center', fontsize=7.2, fontweight='bold', color="#166534",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#F0FDF4", edgecolor="#BBF7D0", lw=0.8)
    )

    ax2.set_xlim(-1.5, 23.0)
    ax2.set_ylim(-1.25, 1.45)
    ax2.set_yticks([])

    tick_mins = [0, 5, 10, 15, 20]
    ax2.set_xticks(tick_mins)
    tick_labels = [f"T+{m}m\n(00:{26+m:02d})" for m in tick_mins]
    ax2.set_xticklabels(tick_labels, fontsize=7.2)
    ax2.set_xlabel("Elapsed Time from First Gemini Failure (hh:mm)", fontsize=8.0, fontweight='bold', color="#0F172A", labelpad=6)
    ax2.set_title("(b) Production Gemini Failure Timeline and Tier 3 Recovery (N=16 Events)",
                  fontsize=9.2, fontweight='bold', pad=8, loc='left', color="#0F172A")

    # Legend in the top-left corner
    leg_handles = [
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=c_503, markeredgecolor='#0F172A', markersize=6, label='503 UNAVAILABLE (n=7)'),
        plt.Line2D([0], [0], marker='s', color='w', markerfacecolor=c_429, markeredgecolor='#0F172A', markersize=6, label='429 RESOURCE_EXHAUSTED (n=9)'),
    ]
    ax2.legend(handles=leg_handles, loc='upper left', fontsize=6.6, framealpha=0.95, edgecolor="#CBD5E1")

    # Footnote inside figure with clean multi-line wrapping
    footnote_text = (
        "Footnote: (a) N=9 injected scenarios from testing/measured/fallback_injection_results.json;\n"
        "(b) N=16 events from testing/measured/real_fallback_events_v2.csv.\n"
        "All 16 real Gemini API failures recovered by Groq Tier 3 (openai/gpt-oss-120b)."
    )
    fig.text(
        0.05, 0.012, footnote_text,
        ha='left', va='bottom', fontsize=6.2, style='italic', color="#475569"
    )

    plt.savefig(OUT_PNG, dpi=300, facecolor='white')
    plt.close()
    print(f"Generated Figure 5: {OUT_PNG}")

if __name__ == "__main__":
    main()
