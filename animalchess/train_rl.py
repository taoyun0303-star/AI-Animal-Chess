"""
Distributed Reinforcement Learning Trainer
------------------------------------------
Standalone script for training the Q-Learning agent via Self-Play.
Features:
- Checkpoint System for long-running training.
- Dynamic Memory Pruning to manage state space explosion.
"""

import pickle
import os
import random
import time
import csv
import gc
from pathlib import Path
import sys
from typing import Dict, Optional, List

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "models"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Allow both `python -m animalchess.train_rl` and direct script execution.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from experiments.rl_engine_for_training import RLEngine, TEAM_RED, TEAM_BLUE

# ===========================
# HYPERPARAMETERS & CONFIGURATION
# ===========================
EPISODES = 10_000_000         # Target total episodes
LEARNING_RATE = 0.05          # Lower learning rate for fine-tuning pre-trained models
DISCOUNT_FACTOR = 0.95        # How much to value future rewards
EPSILON = 0.1                 # Exploration rate (10% random moves)

# --- Output paths ---
OUTPUT_RED_MODEL = MODEL_DIR / 'q_table_red_peer2.pkl'
OUTPUT_BLUE_MODEL = MODEL_DIR / 'q_table_blue_peer2.pkl'
LOG_FILE_PATH = EXPERIMENT_DIR / "training_log.csv"

# --- System settings ---
SAVE_INTERVAL = 50_000        # Save a checkpoint every 50k episodes
LOG_INTERVAL = 1_000          # Log stats to CSV every 1k episodes
PRUNE_INTERVAL = 50_000       # Prune memory every 50k episodes
PRUNE_THRESHOLD = 3           # States visited <= 3 times will be pruned


class QLearningAgent:
    """
    An agent that learns to play using Q-Learning with a tabular Q-Table.
    """
    def __init__(self, team_id: int):
        self.team_id = team_id
        self.q_table: Dict[bytes, Dict] = {}

    def get_q(self, state: bytes, move: tuple) -> float:
        """Safely retrieve the Q-value for a state-action pair."""
        if state not in self.q_table:
            return 0.0
        return self.q_table[state].get('moves', {}).get(move, 0.0)

    def update_q(self, state: bytes, move: tuple, reward: float, next_state: bytes, next_legal_moves: List[tuple]):
        """Update the Q-value based on the Bellman equation."""
        if state not in self.q_table:
            self.q_table[state] = {"moves": {}, "visits": 0}
        
        self.q_table[state]['visits'] += 1
        current_q = self.q_table[state].get('moves', {}).get(move, 0.0)
        
        # Find the maximum Q-value for the next state
        max_next_q = 0.0
        if next_state in self.q_table and next_legal_moves:
            moves_dict = self.q_table[next_state].get('moves', {})
            possible_qs = [moves_dict.get(m, 0.0) for m in next_legal_moves]
            if possible_qs:
                max_next_q = max(possible_qs)
        
        # Q-Learning formula
        new_q = current_q + LEARNING_RATE * (reward + DISCOUNT_FACTOR * max_next_q - current_q)
        self.q_table[state]['moves'][move] = new_q

    def choose_action(self, state: bytes, legal_moves: List[tuple]) -> Optional[tuple]:
        """Choose an action using an epsilon-greedy policy."""
        if not legal_moves: return None
        
        # Exploration
        if random.random() < EPSILON:
            return random.choice(legal_moves)
        
        # Exploitation
        if state not in self.q_table:
            return random.choice(legal_moves)
            
        moves_data = self.q_table[state].get('moves', {})
        if not moves_data:
            return random.choice(legal_moves)

        max_q = -float('inf')
        candidates = []
        for move in legal_moves:
            q = moves_data.get(move, 0.0)
            if q > max_q:
                max_q = q
                candidates = [move]
            elif q == max_q:
                candidates.append(move)
        
        return random.choice(candidates) if candidates else random.choice(legal_moves)

    def prune_memory(self):
        """Removes states with low visit counts to save memory."""
        initial_size = len(self.q_table)
        keys_to_delete = [
            k for k, v in self.q_table.items() if v.get("visits", 0) <= PRUNE_THRESHOLD
        ]
        for k in keys_to_delete:
            del self.q_table[k]
        
        deleted_count = len(keys_to_delete)
        print(f"Agent {self.team_id} Pruned: {initial_size} -> {len(self.q_table)} (Removed {deleted_count} states)")


def train():
    """Main training loop."""
    env = RLEngine()
    red_agent = QLearningAgent(TEAM_RED)
    blue_agent = QLearningAgent(TEAM_BLUE)

    start_episode = 1
    
    # --- Resume from Checkpoint ---
    # Load Red model if exists
    if os.path.exists(OUTPUT_RED_MODEL):
        print("="*40)
        print(f"Resuming Red agent from: {OUTPUT_RED_MODEL}")
        try:
            with open(OUTPUT_RED_MODEL, 'rb') as f:
                red_agent.q_table = pickle.load(f)
            print(f"Red Model loaded. States: {len(red_agent.q_table)}")
        except Exception as e:
            print(f"ERROR: Failed to load Red model: {e}")
        print("="*40)

    # Load Blue model if exists
    if os.path.exists(OUTPUT_BLUE_MODEL):
        print("="*40)
        print(f"Resuming Blue agent from: {OUTPUT_BLUE_MODEL}")
        try:
            with open(OUTPUT_BLUE_MODEL, 'rb') as f:
                blue_agent.q_table = pickle.load(f)
            print(f"Blue Model loaded. States: {len(blue_agent.q_table)}")
        except Exception as e:
            print(f"ERROR: Failed to load Blue model: {e}")
        print("="*40)

    # Resume episode count from log file
    if os.path.exists(LOG_FILE_PATH):
        try:
            with open(LOG_FILE_PATH, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if len(lines) > 1:
                    last_line = lines[-1].strip()
                    if last_line:
                        start_episode = int(last_line.split(',')[0]) + 1
        except Exception as e:
            print(f"Could not read log file to resume episode count: {e}")

    log_mode = 'a' if start_episode > 1 else 'w'
    
    print(f"Training starts from Episode {start_episode}. Target: {EPISODES}.")
    print(f"Log mode: {'Append' if log_mode == 'a' else 'New File'}")
    
    log_file = open(LOG_FILE_PATH, log_mode, newline="", encoding="utf-8")
    csv_writer = csv.writer(log_file)
    
    if log_mode == 'w':
        csv_writer.writerow(["Episode", "Red_Wins", "Blue_Wins", "Draws", "Time_Seconds", "Memory_Red", "Memory_Blue"])
    
    start_time = time.time()
    win_counts = {TEAM_RED: 0, TEAM_BLUE: 0, 'Draw': 0}

    try:
        for episode in range(start_episode, EPISODES + 1):
            state = env.reset()
            done = False
            
            while not done:
                current_turn = env.turn
                agent = red_agent if current_turn == TEAM_RED else blue_agent
                
                legal_moves = env.get_legal_moves()
                if not legal_moves:
                    done = True
                    winner = TEAM_BLUE if current_turn == TEAM_RED else TEAM_RED
                    # Punish agent for getting stuck
                    agent.update_q(state, None, -1000, None, []) 
                    break

                action = agent.choose_action(state, legal_moves)
                next_state, reward, done, winner = env.step(action)
                
                next_legal_moves = env.get_legal_moves()
                agent.update_q(state, action, reward, next_state, next_legal_moves)
                state = next_state
            
            # Record winner
            if winner is not None: win_counts[winner] += 1
            else: win_counts['Draw'] += 1

            # Logging
            if episode % LOG_INTERVAL == 0:
                elapsed = time.time() - start_time
                mem_red = len(red_agent.q_table)
                mem_blue = len(blue_agent.q_table)
                print(f"Ep {episode}: Red {win_counts[TEAM_RED]}, Blue {win_counts[TEAM_BLUE]}, Draw {win_counts['Draw']} | Mem: R({mem_red}), B({mem_blue})")
                csv_writer.writerow([episode, win_counts[TEAM_RED], win_counts[TEAM_BLUE], win_counts['Draw'], round(elapsed, 2), mem_red, mem_blue])
                log_file.flush()
                win_counts = {TEAM_RED: 0, TEAM_BLUE: 0, 'Draw': 0}

            # Memory Management
            if episode % PRUNE_INTERVAL == 0 and episode > start_episode:
                print(f"\n--- Episode {episode}: Triggering memory prune ---")
                red_agent.prune_memory()
                blue_agent.prune_memory()
                gc.collect()
                print("--- Memory prune complete ---\n")

            # Checkpoint Saving
            if episode % SAVE_INTERVAL == 0 and episode > start_episode:
                print(f"\n--- Saving checkpoint (Episode {episode}) ---")
                try:
                    with open(OUTPUT_RED_MODEL, "wb") as f: pickle.dump(red_agent.q_table, f)
                    with open(OUTPUT_BLUE_MODEL, "wb") as f: pickle.dump(blue_agent.q_table, f)
                    print("Checkpoint saved successfully.\n")
                except Exception as e:
                    print(f"!!! Checkpoint failed: {e}. Retrying after emergency prune...")
                    red_agent.prune_memory(); blue_agent.prune_memory(); gc.collect()
                    with open(OUTPUT_RED_MODEL, "wb") as f: pickle.dump(red_agent.q_table, f)
                    with open(OUTPUT_BLUE_MODEL, "wb") as f: pickle.dump(blue_agent.q_table, f)
                    print("Checkpoint saved after emergency prune.\n")

    except KeyboardInterrupt:
        print("\nTraining interrupted. Saving final models...")
        final_red_model = OUTPUT_RED_MODEL.with_name(f"{OUTPUT_RED_MODEL.stem}_final.pkl")
        final_blue_model = OUTPUT_BLUE_MODEL.with_name(f"{OUTPUT_BLUE_MODEL.stem}_final.pkl")
        with final_red_model.open("wb") as f: pickle.dump(red_agent.q_table, f)
        with final_blue_model.open("wb") as f: pickle.dump(blue_agent.q_table, f)
        print("Final models saved with '_final.pkl' suffix.")
    finally:
        log_file.close()
        print("CSV log file closed.")

if __name__ == "__main__":
    train()
