"""
Visualization Script: Detailed Memory Analysis (Fig. 15 / Cross-ref)
--------------------------------------------------------------------
Generates a wide, detailed chart comparing memory usage over time.
Expands on the analysis presented in the methodology section.
- Data Source: Simulated data representing Python memory behavior.
- Output: fig_memory_analysis_wide.pdf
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
    "axes.labelsize": 11,  
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.linewidth": 1.0
})
DOUBLE_COLUMN_WIDTH = 7.16 

COLOR_OPTIMIZED = '#00E1EE'
COLOR_BASELINE = '#F9F871'

sim_steps = np.arange(0, 2001, 100)
memory_undo = 50 + np.random.normal(0, 1.5, len(sim_steps))
base_growth = np.linspace(60, 350, len(sim_steps))
memory_deepcopy = base_growth + np.random.normal(0, 10, len(sim_steps))
memory_deepcopy = np.maximum.accumulate(memory_deepcopy)

fig, ax = plt.subplots(
    figsize=(DOUBLE_COLUMN_WIDTH, DOUBLE_COLUMN_WIDTH / 2.2), 
    dpi=300
)

ax.plot(
    sim_steps, memory_deepcopy, 
    label='Standard MCTS (Deepcopy-based)', 
    color=COLOR_BASELINE, 
    linewidth=3, 
    zorder=3
)
ax.plot(
    sim_steps, memory_undo, 
    label='Optimized MCTS (Undo-Move)', 
    color=COLOR_OPTIMIZED, 
    linewidth=3, 
    linestyle='--', 
    zorder=3
)

ax.fill_between(
    sim_steps, 
    memory_undo, 
    memory_deepcopy, 
    color=COLOR_BASELINE, 
    alpha=0.2, 
    label='Memory Overhead', 
    zorder=2
)
arrow_props = dict(
    arrowstyle="->,head_width=0.4,head_length=0.8",
    connectionstyle="angle3,angleA=0,angleB=-90",
    color='black'
)
ax.annotate(
    'GC Overhead & Linear Growth', 
    xy=(1500, 260), 
    xytext=(1000, 150),
    arrowprops=arrow_props,
    fontsize=10,
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.7)
)

ax.set_xlabel('Number of Simulation Steps')
ax.set_ylabel('Memory Usage (MB)')
ax.set_title('Memory Overhead Analysis of MCTS Implementations', fontsize=14, weight='bold')
ax.legend(loc='upper left')

ax.set_ylim(bottom=0)
ax.set_xlim(left=0)

ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.grid(axis='y', linestyle=':', alpha=0.7, zorder=1)

plt.tight_layout()
plt.savefig("fig_memory_analysis_wide.pdf", format='pdf', bbox_inches='tight')

print("fig_memory_analysis_wide.pdf")
plt.show()