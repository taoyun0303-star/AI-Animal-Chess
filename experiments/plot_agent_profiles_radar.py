"""
Visualization Script: AI Agent Profiles Radar Chart (Fig. 5)
------------------------------------------------------------
Generates a radar chart comparing the heuristic focus of Negamax vs. MCTS.
- Negamax: Heavy focus on Material (Piece Value).
- MCTS: Balanced focus on Mobility and Control.

Output: fig_agent_profiles_radar.pdf
"""

import matplotlib.pyplot as plt
import numpy as np

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & "ELECTRIC TEAL" PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 11,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 9,
    "axes.linewidth": 1.0
})
SINGLE_COLUMN_WIDTH = 3.5

COLOR_HEURISTIC = '#00E1EE' 
COLOR_SIMULATION = '#F9F871'

categories = [
    'Piece Value', 'Mobility', 'River Control', 
    'Den Proximity', 'Trap Control'
]
N = len(categories)

negamax_values = [5, 2, 2, 3, 3]
negamax_values += negamax_values[:1]

mcts_values = [3, 4.5, 3.5, 2.5, 4]
mcts_values += mcts_values[:1]

angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
angles += angles[:1]

fig, ax = plt.subplots(
    figsize=(SINGLE_COLUMN_WIDTH * 1.6, SINGLE_COLUMN_WIDTH * 1.8), # Larger canvas for labels
    subplot_kw=dict(polar=True),
    dpi=300
)

ax.plot(angles, negamax_values, color=COLOR_HEURISTIC, linewidth=2.5, linestyle='solid', label='Negamax (Heuristic-Driven)')
ax.fill(angles, negamax_values, color=COLOR_HEURISTIC, alpha=0.3)

ax.plot(angles, mcts_values, color=COLOR_SIMULATION, linewidth=2.5, linestyle='dashed', label='MCTS (Simulation-Driven)')
ax.fill(angles, mcts_values, color=COLOR_SIMULATION, alpha=0.3)

ax.set_title('Comparison of AI Agent Profiles', fontsize=14, weight='bold', pad=30)

ax.set_xticks(angles[:-1])
ax.set_xticklabels([])

label_positions = {
    'Piece Value':   (angles[0], 5.8, 'left', 'center'),
    'Mobility':      (angles[1], 5.8, 'left', 'bottom'),
    'River Control': (angles[2], 5.8, 'right', 'bottom'),
    'Den Proximity': (angles[3], 5.8, 'right', 'top'),
    'Trap Control':  (angles[4], 5.8, 'left', 'top')
}

for label, (angle, radius, ha, va) in label_positions.items():
    ax.text(angle, radius, label, ha=ha, va=va, size=11)


ax.set_rlabel_position(0)
ax.set_yticks([1, 2, 3, 4, 5])
ax.set_yticklabels(["1", "2", "3", "4", "5"], color="grey", size=9)
ax.set_ylim(0, 5.5)

fig.legend(
    loc='lower center',
    bbox_to_anchor=(0.5, 0.05),
    ncol=2,
    fontsize=10
)

plt.tight_layout(rect=[0, 0.1, 1, 0.9])

plt.savefig("fig_agent_profiles_radar.pdf", format='pdf', bbox_inches='tight')

print("fig_agent_profiles_radar.pdf")
plt.show()
