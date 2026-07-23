"""
Visualization Script: Complexity Scale of Board Games (Fig. 2)
--------------------------------------------------------------
Generates a bar chart comparing the state-space complexity of Animal Chess
against other classic board games.
- Data Source: Hardcoded standard complexity values.
- Output: fig_complexity_scale.pdf
"""

import matplotlib.pyplot as plt
import numpy as np

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & "ELECTRIC TEAL" PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 10,
    "xtick.labelsize": 8,
    "ytick.labelsize": 10,
    "axes.linewidth": 1.0
})
DOUBLE_COLUMN_WIDTH = 7.16

PALETTE = ['#F9F871', '#C6FA85', '#94F8A1', '#61F3BF', '#2AEBDA', '#00E1EE']

games = {
    'Tic-Tac-Toe': 3,
    'Connect 4': 13,
    'Animal Chess': 20,
    'Chess': 47,
    'Go': 170
}

game_names = list(games.keys())
log_complexities = list(games.values())

colors = [PALETTE[int(i)] for i in np.linspace(0, len(PALETTE)-1, len(games))]

fig, ax = plt.subplots(
    figsize=(DOUBLE_COLUMN_WIDTH, DOUBLE_COLUMN_WIDTH / 3.0),
    dpi=300
)

bars = ax.barh(game_names, log_complexities, color=colors, edgecolor='black', linewidth=0.5, zorder=3)

ax.set_xlabel(r'State-Space Complexity ($\log_{10}$ Scale)')
ax.set_title('Complexity Scale of Board Games', fontsize=12, weight='bold')

ax.tick_params(axis='y', length=0)
ax.invert_yaxis()

for i, bar in enumerate(bars):
    width = bar.get_width()
    ax.text(
        width + 2,
        bar.get_y() + bar.get_height() / 2,
        r'$10^{{{}}}$'.format(log_complexities[i]),
        ha='left',
        va='center',
        fontsize=9
    )

animal_chess_index = game_names.index('Animal Chess')
animal_chess_complexity = log_complexities[animal_chess_index]
ax.axvline(x=animal_chess_complexity, color='#00E1EE', linestyle='--', linewidth=1.5, zorder=2)
ax.text(
    animal_chess_complexity, -0.8, 'Target Domain',
    ha='center', va='bottom', color='#00E1EE', fontsize=9, style='italic'
)

ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.grid(axis='x', linestyle=':', alpha=0.5, zorder=0)

ax.set_xlim(0, max(log_complexities) * 1.15)

plt.tight_layout()

plt.savefig("fig_complexity_scale.pdf", format='pdf', bbox_inches='tight')
print("fig_complexity_scale.pdf")
plt.show()