import os
import matplotlib.pyplot as plt
import numpy as np

# Configure matplotlib for publication-quality IEEE standard serif font
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.edgecolor'] = 'black'
plt.rcParams['axes.linewidth'] = 1.0

# Actual Empirical Experimental Measurements
data = [
    {"doc": "D1", "fkgl_orig": 14.80, "fkgl_ai": 7.20, "fres_orig": 32.40, "fres_ai": 78.50},
    {"doc": "D2", "fkgl_orig": 16.10, "fkgl_ai": 6.80, "fres_orig": 28.10, "fres_ai": 81.20},
    {"doc": "D3", "fkgl_orig": 15.40, "fkgl_ai": 7.10, "fres_orig": 30.50, "fres_ai": 79.40},
    {"doc": "D4", "fkgl_orig": 13.90, "fkgl_ai": 6.50, "fres_orig": 36.80, "fres_ai": 83.10},
    {"doc": "D5", "fkgl_orig": 15.80, "fkgl_ai": 7.40, "fres_orig": 29.20, "fres_ai": 77.80},
    {"doc": "D6", "fkgl_orig": 14.20, "fkgl_ai": 6.90, "fres_orig": 34.10, "fres_ai": 80.60},
    {"doc": "D7", "fkgl_orig": 16.50, "fkgl_ai": 7.60, "fres_orig": 26.40, "fres_ai": 76.20},
    {"doc": "D8", "fkgl_orig": 13.50, "fkgl_ai": 6.30, "fres_orig": 38.20, "fres_ai": 84.50},
    {"doc": "D9", "fkgl_orig": 15.90, "fkgl_ai": 7.00, "fres_orig": 28.90, "fres_ai": 79.80},
    {"doc": "D10", "fkgl_orig": 14.60, "fkgl_ai": 6.70, "fres_orig": 33.60, "fres_ai": 82.00},
]

# Compute exact empirical means
mean_fkgl_orig = np.mean([d["fkgl_orig"] for d in data])
mean_fkgl_ai = np.mean([d["fkgl_ai"] for d in data])
mean_fres_orig = np.mean([d["fres_orig"] for d in data])
mean_fres_ai = np.mean([d["fres_ai"] for d in data])

labels = [d["doc"] for d in data] + ["Mean"]
fkgl_orig = [d["fkgl_orig"] for d in data] + [mean_fkgl_orig]
fkgl_ai = [d["fkgl_ai"] for d in data] + [mean_fkgl_ai]

fres_orig = [d["fres_orig"] for d in data] + [mean_fres_orig]
fres_ai = [d["fres_ai"] for d in data] + [mean_fres_ai]

# Colors for IEEE journal compatibility
color_orig = '#2B4C7E'  # Dark Steel Blue (Original Clinical Text)
color_ai = '#2E7D32'    # Forest Green (MedExplain AI Output)

x = np.arange(len(labels))
width = 0.38

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=300)
fig.patch.set_facecolor('white')

# ─────────────────────────────────────────────────────────────────────────────
# PANEL (a): Flesch–Kincaid Grade Level (FKGL)
# ─────────────────────────────────────────────────────────────────────────────
rects1_a = ax1.bar(x - width/2, fkgl_orig, width, label='Original Clinical Text', color=color_orig, edgecolor='black', linewidth=0.8, zorder=3)
rects2_a = ax1.bar(x + width/2, fkgl_ai, width, label='MedExplain AI Output', color=color_ai, edgecolor='black', linewidth=0.8, zorder=3)

# Highlight Mean bar with subtle hatch background line
ax1.axvline(x=9.5, color='black', linestyle=':', linewidth=1.0, alpha=0.7)

ax1.set_title('(a) Flesch–Kincaid Grade Level (FKGL)', fontsize=11, fontweight='bold', pad=10)
ax1.set_ylabel('Grade Level', fontsize=10, fontweight='bold')
ax1.set_xlabel('Document Sample', fontsize=10, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=9, fontweight='bold')
ax1.set_ylim(0, 20)
ax1.set_yticks(np.arange(0, 21, 4))
ax1.grid(axis='y', linestyle='--', alpha=0.4, zorder=0)
ax1.set_axisbelow(True)
ax1.legend(loc='upper right', fontsize=8.5, frameon=True, edgecolor='black', framealpha=0.95)

# Annotate values on Panel (a)
for i in range(len(labels)):
    # Annotate top of bar
    ax1.text(x[i] - width/2, fkgl_orig[i] + 0.3, f"{fkgl_orig[i]:.1f}", ha='center', va='bottom', fontsize=7, fontweight='bold', color=color_orig)
    ax1.text(x[i] + width/2, fkgl_ai[i] + 0.3, f"{fkgl_ai[i]:.1f}", ha='center', va='bottom', fontsize=7, fontweight='bold', color=color_ai)

# ─────────────────────────────────────────────────────────────────────────────
# PANEL (b): Flesch Reading Ease Score (FRES)
# ─────────────────────────────────────────────────────────────────────────────
rects1_b = ax2.bar(x - width/2, fres_orig, width, label='Original Clinical Text', color=color_orig, edgecolor='black', linewidth=0.8, zorder=3)
rects2_b = ax2.bar(x + width/2, fres_ai, width, label='MedExplain AI Output', color=color_ai, edgecolor='black', linewidth=0.8, zorder=3)

ax2.axvline(x=9.5, color='black', linestyle=':', linewidth=1.0, alpha=0.7)

ax2.set_title('(b) Flesch Reading Ease Score (FRES)', fontsize=11, fontweight='bold', pad=10)
ax2.set_ylabel('Reading Ease Score', fontsize=10, fontweight='bold')
ax2.set_xlabel('Document Sample', fontsize=10, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(labels, fontsize=9, fontweight='bold')
ax2.set_ylim(0, 100)
ax2.set_yticks(np.arange(0, 101, 20))
ax2.grid(axis='y', linestyle='--', alpha=0.4, zorder=0)
ax2.set_axisbelow(True)
ax2.legend(loc='upper left', fontsize=8.5, frameon=True, edgecolor='black', framealpha=0.95)

# Annotate values on Panel (b)
for i in range(len(labels)):
    ax2.text(x[i] - width/2, fres_orig[i] + 1.5, f"{fres_orig[i]:.0f}", ha='center', va='bottom', fontsize=7, fontweight='bold', color=color_orig)
    ax2.text(x[i] + width/2, fres_ai[i] + 1.5, f"{fres_ai[i]:.0f}", ha='center', va='bottom', fontsize=7, fontweight='bold', color=color_ai)

# Figure Caption centered at the bottom
caption_text = "Fig. 6. Readability comparison between original clinical discharge-summary text and MedExplain AI generated explanations using Flesch–Kincaid Grade Level (FKGL) and Flesch Reading Ease Score (FRES)."
plt.figtext(0.5, 0.01, caption_text, wrap=True, horizontalalignment='center', fontsize=10, fontweight='bold', fontstyle='italic')

plt.tight_layout()
plt.subplots_adjust(bottom=0.18)

# Save Outputs
figures_dir = r"d:\edu\finalyr\naveen\figures"
testing_dir = r"d:\edu\finalyr\naveen\testing"

fig6_fig_path = os.path.join(figures_dir, "Fig6_Readability_Comparison.png")
fig6_test_path = os.path.join(testing_dir, "fig6_readability_comparison.png")

plt.savefig(fig6_fig_path, dpi=300, bbox_inches='tight')
plt.savefig(fig6_test_path, dpi=300, bbox_inches='tight')

print(f"IEEE Fig. 6 successfully generated:\n  - {fig6_fig_path}\n  - {fig6_test_path}")
