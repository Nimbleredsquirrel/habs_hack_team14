from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# Draws figure 3 (complementary analysis) from results/complementary_analysis_by_score.csv,
# a copy of the multimodal_results.csv output of notebook 4.
# Same data and encoding as the notebook figure, redrawn at print size.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

d = pd.read_csv(ROOT / 'results/complementary_analysis_by_score.csv')
MODELS = ['EEG only', 'Heart only', 'Heart + breathing', 'EEG + heart + breathing']
PANELS = [  # score name in the CSV, panel title, x-axis label
    ('Gain in MAE vs video mean', 'A  Gain in raw MAE', 'Rating points (positive = better)'),
    ('Within-person Spearman ρ', 'B  Within-person Spearman ρ', 'Mean over participants'),
    ('Gain in within-person MAE', 'C  Gain in within-person MAE', 'Rating points (positive = better)'),
]
BLUE = '#257de0'; GREY = '#b4b4b4'; DARK = '#444444'; INK = '#191919'
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'axes.edgecolor': '#999999'})
fig, axes = plt.subplots(1, 3, figsize=(8.4, 3.7), sharey=True)
y = np.arange(len(MODELS))[::-1]
for ax, (score, title, xlabel) in zip(axes, PANELS):
    t = d[d.score == score].set_index('model').loc[MODELS]
    ax.hlines(y, t.null_p5, t.null_p95, color=GREY, lw=7, zorder=1)
    ax.plot(t.null_mean, y, '|', color=DARK, ms=16, mew=1.8, zorder=2)
    ax.plot(t['true'], y, 'o', color=BLUE, ms=8, mec='white', mew=1.2, zorder=3)
    for yy, v, p in zip(y, t['true'], t.p):
        ax.annotate(f'p* = {p:.2f}', (v, yy), xytext=(0, 9), textcoords='offset points',
                    ha='center', fontsize=8.5, color=INK)
    ax.axvline(0, color='#888888', lw=0.8, ls='--', zorder=0)
    ax.set_title(title, loc='left', fontsize=9.5, color=INK)
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylim(-0.6, len(MODELS) - 0.25)
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(axis='x', labelsize=8.5)
axes[2].set_xticks([-0.01, -0.005, 0, 0.005, 0.01], ['−0.01', '', '0', '', '0.01'])
axes[1].set_title(PANELS[1][1].replace('Spearman ', ''), loc='left', fontsize=9.5, color=INK)
axes[0].set_yticks(y)
axes[0].set_yticklabels(MODELS, fontsize=9)
handles = [plt.Line2D([], [], color=GREY, lw=7),
           plt.Line2D([], [], color=DARK, marker='|', ls='', ms=14, mew=1.8),
           plt.Line2D([], [], color=BLUE, marker='o', ls='', ms=8)]
fig.legend(handles, ['Training-label controls (100 runs), 5th–95th percentile',
                     'Control mean', 'True model'],
           loc='lower center', ncol=3, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=2.0)
fig.savefig(ROOT / 'figures/figure3_complementary_analysis.png', dpi=300, bbox_inches='tight')
