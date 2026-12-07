import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Configure matplotlib for publication-quality IEEE style
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.edgecolor'] = 'black'
plt.rcParams['axes.linewidth'] = 1.0

fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# Scenarios & Categories
scenarios = [
    "Normal",
    "Gemini Failure",
    "Gemini + Qwen\nFailure",
    "All Tiers\nFailure"
]

# EMPIRICAL MEASURED EXPERIMENTAL RESULTS (N=20 per scenario)
measured_counts = [20, 20, 20, 20]
x = np.arange(len(scenarios))
width = 0.52

# IEEE Publication Solid Colors (No Gradients)
colors = [
    '#1f77b4',  # Tier-1 Success (Slate Blue)
    '#2ca02c',  # Tier-2 Recovery (Forest Green)
    '#ff7f0e',  # Tier-3 Recovery (Amber/Orange)
    '#d62728'   # Complete Failure (Crimson)
]

hatches = ['//', '\\\\', '||', '--']

bars = []
for i in range(len(scenarios)):
    bar = ax.bar(
        x[i], measured_counts[i], width,
        color=colors[i],
        edgecolor='black',
        linewidth=1.1,
        hatch=hatches[i],
        zorder=3
    )
    bars.append(bar)

# Grid lines behind bars
ax.set_axisbelow(True)
ax.yaxis.grid(True, linestyle='--', color='gray', alpha=0.5, zorder=0)
ax.xaxis.grid(False)

# Labels & Axes
ax.set_xlabel('Controlled Failure Scenario', fontsize=11, fontweight='bold', labelpad=8)
ax.set_ylabel('Number of Test Cases', fontsize=11, fontweight='bold', labelpad=8)
ax.set_xticks(x)
ax.set_xticklabels(scenarios, fontsize=10, fontweight='bold')
ax.set_ylim(0, 26)
ax.set_yticks([0, 5, 10, 15, 20, 25])

# Empirical Data Annotations over Bars
annotations = [
    "Tier-1 Success\nN = 20\nOutcome = 20 (100%)",
    "Tier-2 Recovery\nN = 20\nRecovered = 20 (100%)",
    "Tier-3 Recovery\nN = 20\nRecovered = 20 (100%)",
    "Complete Failure\nN = 20\nFailure = 20 (100%)"
]

for i, (bar, text) in enumerate(zip(bars, annotations)):
    h = measured_counts[i]
    ax.text(
        x[i], h + 0.8, text,
        ha='center', va='bottom',
        fontsize=8.5, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='black', linewidth=0.8, alpha=0.95),
        zorder=5
    )

# Secondary Panel / Legend Box (Top Right)
legend_patches = [
    mpatches.Patch(facecolor=colors[0], edgecolor='black', hatch=hatches[0], label='Tier-1 Success (Gemini 2.5 Flash)'),
    mpatches.Patch(facecolor=colors[1], edgecolor='black', hatch=hatches[1], label='Tier-2 Recovery (Qwen/Qwen3.6-27B)'),
    mpatches.Patch(facecolor=colors[2], edgecolor='black', hatch=hatches[2], label='Tier-3 Recovery (OpenAI GPT-OSS-120B)'),
    mpatches.Patch(facecolor=colors[3], edgecolor='black', hatch=hatches[3], label='Complete Failure (HTTP 500 / Exception)')
]

leg = ax.legend(
    handles=legend_patches,
    title=r'$\bf{Inference\ Tier\ Outcome}$',
    loc='upper right',
    fontsize=8.5,
    title_fontsize=9,
    frameon=True,
    facecolor='white',
    edgecolor='black',
    framealpha=1.0
)
leg.get_frame().set_linewidth(0.8)

# Rule / Annotation text box at top left
annotation_str = "Note: Fallback is invoked only after the preceding inference tier fails."
ax.text(
    0.02, 0.93, annotation_str,
    transform=ax.transAxes,
    fontsize=9, fontstyle='italic', fontweight='bold',
    bbox=dict(boxstyle='square,pad=0.4', facecolor='#f8f9fa', edgecolor='black', linewidth=0.8),
    zorder=5
)

# Caption text centered at figure bottom
caption_text = "Fig. 5. Controlled evaluation of MedExplain AI’s sequential multi-tier inference fallback, showing recovery through Qwen and GPT-OSS following simulated upstream model failures."
plt.figtext(
    0.5, 0.015, caption_text,
    wrap=True, horizontalalignment='center',
    fontsize=10.5, fontweight='bold', fontstyle='italic'
)

plt.tight_layout()
plt.subplots_adjust(bottom=0.18, top=0.95)

# Save Outputs
figures_dir = r"d:\edu\finalyr\naveen\figures"
testing_dir = r"d:\edu\finalyr\naveen\testing"

fig5_fig_path = os.path.join(figures_dir, "Fig5_Controlled_MultiTier_Fallback_Evaluation.png")
fig5_test_path = os.path.join(testing_dir, "fig5_multi_tier_fallback.png")

plt.savefig(fig5_fig_path, dpi=300, bbox_inches='tight')
plt.savefig(fig5_test_path, dpi=300, bbox_inches='tight')

print(f"Empirically Measured Fig. 5 successfully generated:\n  - {fig5_fig_path}\n  - {fig5_test_path}")
