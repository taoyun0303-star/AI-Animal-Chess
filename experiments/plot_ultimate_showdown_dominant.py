"""
Visualization Script: Ultimate Showdown Results (Fig. 13)
---------------------------------------------------------
Visualizes the dominant performance (100% win rate) of Hybrid RL-MCTS
against all Negamax baselines.
- Data Source: Hardcoded from Experiment 3 final results.
- Output: fig_ultimate_showdown_dominant.pdf
"""

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 11,
    "axes.linewidth": 1.0,
    "text.color": "black",
    "axes.labelcolor": "black",
    "xtick.color": "black",
    "ytick.color": "black"
})
SINGLE_COLUMN_WIDTH = 3.5

COLOR_VS_D1 = '#2AEBDA'
COLOR_VS_D2 = '#94F8A1'
COLOR_VS_D3 = '#F9F871'

results = {
    "vs Negamax D1": {'wins': 20, 'draws': 0, 'losses': 0},
    "vs Negamax D2": {'wins': 20, 'draws': 0, 'losses': 0},
    "vs Negamax D3": {'wins': 20, 'draws': 0, 'losses': 0}
}
total_games_per_match = 20

labels = list(results.keys())
wins_data = [d['wins'] for d in results.values()]
colors = [COLOR_VS_D1, COLOR_VS_D2, COLOR_VS_D3]

fig, ax = plt.subplots(
    figsize=(SINGLE_COLUMN_WIDTH * 1.6, SINGLE_COLUMN_WIDTH * 0.8),
    dpi=300
)


bars = ax.barh(labels, wins_data, color=colors, height=0.6, edgecolor='black', linewidth=0.7)


ax.set_title('Hybrid RL-MCTS: Ultimate Showdown', fontsize=14, weight='bold')
ax.set_xlabel(f'Number of Wins (out of {total_games_per_match})')

ax.invert_yaxis()

for bar in bars:
    width = bar.get_width()
    ax.text(
        width + 0.3, 
        bar.get_y() + bar.get_height() / 2,
        f'{int(width)} ({width/total_games_per_match:.0%})',
        ha='left',
        va='center',
        fontsize=9
    )


ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.grid(axis='x', linestyle=':', alpha=0.7)
ax.set_xlim(0, total_games_per_match + 3) 

plt.tight_layout()
plt.savefig("fig_ultimate_showdown_dominant.pdf", format='pdf', bbox_inches='tight')

print("fig_ultimate_showdown_dominant.pdf")
plt.show()