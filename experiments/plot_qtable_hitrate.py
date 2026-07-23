"""
Visualization Script: Q-Table Hit Rate Analysis (Fig. 14)
---------------------------------------------------------
Visualizes the drop-off in Q-Table hits as the game progresses.
Demonstrates the transition from Knowledge (Opening) to Search (Mid-game).
- Data Source: Hardcoded (derived from collect_hit_rate_data.py results).
- Output: fig_qtable_hitrate.pdf
"""

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.ticker as mtick

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & "ELECTRIC TEAL" PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.linewidth": 1.0,
    "text.color": "black",
    "axes.labelcolor": "black",
    "xtick.color": "black",
    "ytick.color": "black"
})
SINGLE_COLUMN_WIDTH = 3.5

COLOR_KNOWLEDGE = '#00E1EE' 
COLOR_SEARCH = '#94F8A1'   


labels = ['1-5', '6-10', '11-15', '16-20', '21-25', '26+']
hit_rates = [1.00, 0.12, 0.00, 0.00, 0.00, 0.00] 

fig, ax = plt.subplots(
    figsize=(SINGLE_COLUMN_WIDTH * 1.3, SINGLE_COLUMN_WIDTH), 
    dpi=300
)

bar_colors = [COLOR_KNOWLEDGE if i == 0 else COLOR_SEARCH for i in range(len(labels))]

bars = ax.bar(
    labels, 
    hit_rates, 
    color=bar_colors, 
    edgecolor='black', 
    linewidth=0.8,
    width=0.7,
    zorder=3
)

for bar in bars:
    height = bar.get_height()
    if height > 0: 
        ax.text(
            bar.get_x() + bar.get_width() / 2, 
            height + 0.02, 
            f'{height:.0%}', 
            ha='center', va='bottom', 
            fontsize=10, weight='bold'
        )
    elif height == 0:
        ax.text(
            bar.get_x() + bar.get_width() / 2, 
            height + 0.02, 
            '0%', 
            ha='center', va='bottom', 
            fontsize=10, weight='bold'
        )


ax.axvline(x=0.5, color='gray', linestyle='--', linewidth=0.8, alpha=0.6, zorder=2)


ax.text(0.1, 1.2, 'Opening Phase\n(Knowledge)', ha='center', va='center', 
        fontsize=9, style='italic', weight='bold')

mid_x = (len(labels) - 1) / 2 + 0.5 
ax.text(mid_x, 1.2, 'Mid/Endgame Phase (Search)', ha='center', va='center', 
        fontsize=9, style='italic', weight='bold')

ax.set_ylim(0, 1.35) 
ax.set_ylabel('Q-Table Hit Rate')
ax.set_xlabel('Game Moves (in 5-move intervals)')
ax.set_title('Q-Table Hit Rate by Game Phase', fontsize=12, weight='bold', pad=15)

ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

ax.grid(axis='y', linestyle=':', alpha=0.5, zorder=0)

plt.tight_layout()
plt.savefig("fig_qtable_hitrate.pdf", format='pdf', bbox_inches='tight')
print("fig_qtable_hitrate.pdf")
plt.show()