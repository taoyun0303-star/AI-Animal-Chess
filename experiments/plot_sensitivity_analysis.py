"""
Visualization Script: MCTS Parameter Sensitivity (Fig. 12)
----------------------------------------------------------
Plots the win rate of MCTS against Negamax-D2 for different exploration constants (C).
Demonstrates that C approx sqrt(2) is optimal.
- Data Source: Hardcoded from Experiment 2 results.
- Output: fig_sensitivity_analysis.pdf
"""

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & "ELECTRIC TEAL" PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 10,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.linewidth": 1.0
})
SINGLE_COLUMN_WIDTH = 3.5

COLOR_CURVE = '#00E1EE'      
COLOR_OPTIMAL = '#F9F871'    
COLOR_POINTS = '#2AEBDA'     

x_data = np.array([1.0, 1.414, 2.0])
y_data = np.array([0.45, 0.65, 0.35])

x_smooth = np.linspace(x_data.min(), x_data.max(), 300)
spline = make_interp_spline(x_data, y_data, k=2) 
# Quadratic spline for a smooth U-shape
y_smooth = spline(x_smooth)

fig, ax = plt.subplots(
    figsize=(SINGLE_COLUMN_WIDTH * 1.2, SINGLE_COLUMN_WIDTH * 0.8),
    dpi=300
)

ax.plot(x_smooth, y_smooth, color=COLOR_CURVE, linewidth=2.5, zorder=2)

ax.fill_between(x_smooth, y_smooth, 0, color=COLOR_CURVE, alpha=0.1, zorder=1)

ax.scatter(x_data, y_data, color='white', s=80, edgecolors=COLOR_POINTS, linewidth=2, zorder=3, label='Experimental Points')

ax.scatter(1.414, 0.65, color=COLOR_OPTIMAL, s=100, edgecolors='black', linewidth=1.0, zorder=4, label='Optimal Point')

ax.annotate(
    'Optimal\n' + r'($C \approx \sqrt{2}$, 65%)', 
    xy=(1.414, 0.65), 
    xytext=(1.414, 0.75),
    ha='center', va='bottom',
    arrowprops=dict(arrowstyle='->', color='black', lw=1.0),
    fontsize=9, color='black', weight='bold',
    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.7)
)


ax.set_xlim(0.9, 2.1)
ax.set_ylim(0.2, 0.85) 
ax.set_xlabel(r'Exploration Constant ($C$)')
ax.set_ylabel('Win Rate')

ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))

ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.grid(axis='y', linestyle=':', alpha=0.7)

plt.tight_layout()
plt.savefig("fig_sensitivity_analysis.pdf", format='pdf', bbox_inches='tight')

print("fig_sensitivity_analysis.pdf")
plt.show()