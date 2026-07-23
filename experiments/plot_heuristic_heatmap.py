"""
Visualization Script: Positional Heuristic Heatmap (Fig. 6)
-----------------------------------------------------------
Visualizes the positional bonus matrix for the Elephant piece, illustrating
the heuristic's encouragement of forward movement.
- Data Source: Hardcoded from settings.py (Elephant POS_SCORE).
- Output: fig_heuristic_heatmap.pdf
"""

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
import matplotlib.lines as mlines

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & ACADEMIC PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "axes.linewidth": 1.0
})
SINGLE_COLUMN_WIDTH = 3.5

CMAP = 'YlGnBu'
COLOR_RIVER = '#00E1EE'
COLOR_TRAP = '#FF5733'
COLOR_DEN = '#F9F871'
# ==========================================================

heuristic_data = np.array([
    [80, 80, 80, 80, 80, 80, 80],
    [70, 70, 70, 70, 70, 70, 70],
    [60, 60, 60, 60, 60, 60, 60],
    [50, 50, 50, 50, 50, 50, 50],
    [40, 40, 40, 40, 40, 40, 40],
    [30, 30, 30, 30, 30, 30, 30],
    [20, 20, 20, 20, 20, 20, 20],
    [10, 10, 10, 10, 10, 10, 10],
    [0, 0, 0, 0, 0, 0, 0]
])

# Terrain coordinates (row, col)
# Assuming a 9x7 board (9 rows, 7 cols) based on your data shape
river_coords = [(3,1), (3,2), (3,4), (3,5), 
                (4,1), (4,2), (4,4), (4,5), 
                (5,1), (5,2), (5,4), (5,5)]
# Assuming Red starts top, Blue bottom for this visualization
red_traps = [(0,2), (0,4), (1,3)]
red_den = (0,3)
blue_traps = [(8,2), (8,4), (7,3)]
blue_den = (8,3)

fig, ax = plt.subplots(
    figsize=(SINGLE_COLUMN_WIDTH * 1.8, SINGLE_COLUMN_WIDTH * 2),
    dpi=300
)

im = ax.imshow(heuristic_data, cmap=CMAP, aspect='auto', vmin=0, vmax=80)

for r in range(heuristic_data.shape[0]):
    for c in range(heuristic_data.shape[1]):
        text_color = "white" if heuristic_data[r, c] > 45 else "black"
        ax.text(
            c, r, heuristic_data[r, c], 
            ha="center", 
            va="center", 
            color=text_color, 
            fontsize=11,   
            weight='bold'   
        )

def draw_borders(coords, color):
    for r, c in coords:
        rect = patches.Rectangle((c-0.5, r-0.5), 1, 1, linewidth=2.5, edgecolor=color, facecolor='none')
        ax.add_patch(rect)

draw_borders(river_coords, COLOR_RIVER)
draw_borders(red_traps, COLOR_TRAP)
draw_borders([red_den], COLOR_DEN)
draw_borders(blue_traps, COLOR_TRAP)
draw_borders([blue_den], COLOR_DEN)


ax.set_title("Positional Heuristic for Elephant\n(Red's Perspective)", fontsize=14, weight='bold', pad=15)

ax.set_xticks(np.arange(heuristic_data.shape[1]))
# Your board is 7 columns wide (0-6), let's assume this is correct.
ax.set_xticklabels(np.arange(heuristic_data.shape[1])) 
ax.set_yticks(np.arange(heuristic_data.shape[0]))
# Board is 9 rows high (0-8)
ax.set_yticklabels(np.arange(heuristic_data.shape[0])) 
ax.set_xlabel("Board Column (x)")
ax.set_ylabel("Board Row (y)")

# Let's keep X-axis at the bottom for standard view
# ax.tick_params(top=True, bottom=False, labeltop=True, labelbottom=False)
# plt.setp(ax.get_xticklabels(), rotation=-30, ha="right", rotation_mode="anchor")

ax.set_xticks(np.arange(heuristic_data.shape[1]+1)-.5, minor=True)
ax.set_yticks(np.arange(heuristic_data.shape[0]+1)-.5, minor=True)
ax.grid(which="minor", color="white", linestyle='-', linewidth=2)
ax.tick_params(which="minor", bottom=False, left=False)

cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label('Positional Value', rotation=-90, va="bottom")

river_patch = mlines.Line2D([], [], color=COLOR_RIVER, linewidth=3, label='River')
trap_patch = mlines.Line2D([], [], color=COLOR_TRAP, linewidth=3, label='Trap')
den_patch = mlines.Line2D([], [], color=COLOR_DEN, linewidth=3, label='Den')

fig.legend(
    handles=[river_patch, trap_patch, den_patch],
    loc='lower center',
    bbox_to_anchor=(0.5, -0.02),
    ncol=3,
    fontsize=10,
    frameon=True,
    edgecolor='black'
)

plt.tight_layout(rect=[0, 0.05, 1, 0.95])
plt.savefig("fig_heuristic_heatmap.pdf", format='pdf', bbox_inches='tight')

print("fig_heuristic_heatmap.pdf")
plt.show()