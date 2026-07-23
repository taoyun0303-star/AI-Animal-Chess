"""
=====================================================
==         ULTIMATE TOURNAMENT VISUALIZER          ==
==              (All-Black Text Version)           ==
=====================================================
Reads 'ultimate_tournament_results.csv' and generates the final
heatmap and power ranking chart with all text in black for clarity.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
import os

# ==========================================================
# IEEE FIGURE "GOLDEN TEMPLATE" & "ELECTRIC TEAL" PALETTE
# ==========================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 9,
    "axes.labelsize": 10,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.linewidth": 1.0,
    # Ensure all text elements default to black
    "text.color": "black",
    "axes.labelcolor": "black",
    "xtick.color": "black",
    "ytick.color": "black"
})
DOUBLE_COLUMN_WIDTH = 7.16

# Color palette
PALETTE = ['#00E1EE', '#2AEBDA', '#61F3BF', '#94F8A1', '#C6FA85', '#F9F871']
custom_cmap = LinearSegmentedColormap.from_list("custom_gradient", PALETTE)
# ==========================================================

def plot_from_csv(csv_path):
    """
    Main function to read CSV, process data, and generate the plot.
    """
    if not os.path.exists(csv_path):
        print(f"ERROR: CSV file not found at '{csv_path}'")
        return

    # 1. Read and Process Data
    df = pd.read_csv(csv_path)
    
    desired_order = [
        "Negamax-D1", "Negamax-D2", "Negamax-D3",
        "MCTS-500", "MCTS-1000", "MCTS-2000", "Hybrid-RL"
    ]
    agent_names = [name for name in desired_order if name in pd.unique(df[['AgentA', 'AgentB']].values.ravel('K'))]
    
    n_agents = len(agent_names)
    win_rate_matrix = np.full((n_agents, n_agents), 0.5)

    for index, row in df.iterrows():
        agent_a, agent_b = row['AgentA'], row['AgentB']
        a_wins, a_losses, a_draws = row['A_Wins'], row['A_Losses'], row['A_Draws']
        
        total_games = a_wins + a_losses + a_draws
        if total_games == 0: continue
        
        win_rate_a = (a_wins + 0.5 * a_draws) / total_games
        win_rate_b = 1.0 - win_rate_a

        try:
            idx_a = agent_names.index(agent_a)
            idx_b = agent_names.index(agent_b)
        except ValueError:
            continue

        win_rate_matrix[idx_a, idx_b] = win_rate_a
        win_rate_matrix[idx_b, idx_a] = win_rate_b

    # 2. Create the Plot
    fig, (ax1, ax2) = plt.subplots(
        nrows=1, ncols=2,
        figsize=(DOUBLE_COLUMN_WIDTH, DOUBLE_COLUMN_WIDTH / 2.2),
        dpi=300,
        gridspec_kw={'width_ratios': [2, 1]}
    )

    # --- (a) Heatmap ---
    im = ax1.imshow(win_rate_matrix, cmap=custom_cmap, vmin=0, vmax=1)
    ax1.set_xticks(np.arange(n_agents))
    ax1.set_yticks(np.arange(n_agents))
    ax1.set_xticklabels(agent_names, rotation=45, ha="right")
    ax1.set_yticklabels(agent_names)
    ax1.set_title("(a) Pairwise Win-Rate Heatmap", fontsize=10)

    # --- CRITICAL CHANGE: All text is now black ---
    for i in range(n_agents):
        for j in range(n_agents):
            ax1.text(j, i, f"{win_rate_matrix[i, j]:.2f}",
                           ha="center", va="center", color="black", fontsize=7) # Forced to black

    # --- (b) Power Ranking Bar Chart ---
    overall_win_rates = np.mean(win_rate_matrix, axis=1) * 100
    sorted_indices = np.argsort(overall_win_rates)

    bar_colors = [PALETTE[int(i)] for i in np.linspace(0, len(PALETTE)-1, n_agents)]

    bars = ax2.barh(
        np.arange(n_agents),
        overall_win_rates[sorted_indices],
        color=np.array(bar_colors)[sorted_indices],
        zorder=3,
        edgecolor='black', # Use black edge for better contrast
        linewidth=0.7
    )
    ax2.set_yticks(np.arange(n_agents))
    ax2.set_yticklabels(np.array(agent_names)[sorted_indices])
    ax2.set_xlabel("Overall Win Rate (%)")
    ax2.set_title("(b) Overall Power Ranking", fontsize=10)
    ax2.grid(axis='x', linestyle=':', alpha=0.7, zorder=0)
    ax2.set_xlim(0, 100)

    ax2.tick_params(axis='y', length=0)
    ax2.invert_yaxis()

    ax2.bar_label(bars, fmt='%.1f%%', padding=2, fontsize=7, color='black') # Forced to black

    # --- Global Settings & Save ---
    fig.suptitle("AI Strength Hierarchy: Ultimate Tournament Results", fontsize=12, weight='bold', color='black')
    plt.tight_layout(rect=[0, 0, 1, 0.92])

    output_filename = "fig_ultimate_tournament_heatmap.pdf"
    plt.savefig(output_filename, format='pdf', bbox_inches='tight')
    print(f"Ultimate heatmap generated (All-Black Text): {output_filename}")
    plt.show()

if __name__ == "__main__":
    csv_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ultimate_tournament_results.csv")
    plot_from_csv(csv_file)
