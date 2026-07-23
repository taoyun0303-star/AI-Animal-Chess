"""
Ultimate Model Fusion Script (ADAPTIVE Version)
------------------------------------------------
Merges multiple Q-Table models using a smart, adaptive strategy.
- If Q-values differ significantly, it uses 'MAX' to capture breakthroughs.
- If Q-values are similar, it uses 'AVG' for stability.
"""

import pickle
import os
from pathlib import Path
from typing import List, Dict, Any

FUSION_METHOD = 'adaptive'    
ADAPTIVE_THRESHOLD = 2.0       
PRUNE_THRESHOLD_FOR_FUSION = 1  

def fuse_multiple_q_tables(
    input_paths: List[str | Path], output_path: str | Path, method: str
):
    if not input_paths: print("ERROR: No input models."); return

    print("\n==================================================")
    print(f"STARTING FUSION -> {os.path.basename(output_path)}")
    print(f"Files to merge: {len(input_paths)}")
    print(f"Strategy: '{method}'")
    if method == 'adaptive':
        print(f"Adaptive Threshold: {ADAPTIVE_THRESHOLD}x")
    print("==================================================")
    
    try:
        print(f"LOADING BASE: {os.path.basename(input_paths[0])} ... ", end="")
        with open(input_paths[0], 'rb') as f: fused_table = pickle.load(f)
        print(f"Done. ({len(fused_table)} states)")
    except Exception as e:
        print(f"\nCRITICAL ERROR: Failed to load base model. {e}"); return

    for i, next_path in enumerate(input_paths[1:], 1):
        try:
            print(f"MERGING [{i}/{len(input_paths)-1}]: {os.path.basename(next_path)} ... ", end="")
            with open(next_path, 'rb') as f: next_table = pickle.load(f)
            print(f"Loaded ({len(next_table)} states). Merging...", end="")
        except Exception as e:
            print(f"\nSkipping corrupted file {next_path}: {e}"); continue

        for state, raw_data_next in next_table.items():
            data_next = _normalize_data(raw_data_next)
            
            if state not in fused_table and data_next.get('visits', 0) <= PRUNE_THRESHOLD_FOR_FUSION:
                continue

            if state in fused_table:
                data_fused = _normalize_data(fused_table[state])
                data_fused['visits'] = data_fused.get('visits', 1) + data_next.get('visits', 1)
                moves_fused = data_fused['moves']
                moves_next = data_next['moves']
                
                for move, q_next in moves_next.items():
                    if move in moves_fused:
                        q_fused = moves_fused[move]
                        
                        if method == 'max':
                            moves_fused[move] = max(q_fused, q_next)
                        elif method == 'avg':
                            moves_fused[move] = (q_fused + q_next) / 2.0
                        elif method == 'adaptive': 
                            min_q = min(abs(q_fused), abs(q_next))
                            max_q = max(abs(q_fused), abs(q_next))
                            
                            if min_q > 0.001 and (max_q / min_q) > ADAPTIVE_THRESHOLD:
                                moves_fused[move] = max(q_fused, q_next)
                            else:
                                moves_fused[move] = (q_fused + q_next) / 2.0
                    else:
                        moves_fused[move] = q_next
                fused_table[state] = data_fused
            else:
                fused_table[state] = data_next
        print(" Done.")

    initial_len = len(fused_table)
    if PRUNE_THRESHOLD_FOR_FUSION > 0:
        print(f"Cleaning up low-visit states (<= {PRUNE_THRESHOLD_FOR_FUSION})... ", end="")
        keys_to_delete = [k for k, v in fused_table.items() if _normalize_data(v).get('visits', 0) <= PRUNE_THRESHOLD_FOR_FUSION]
        for k in keys_to_delete: del fused_table[k]
        print(f"Removed {len(keys_to_delete)} states.")

    print(f"FINAL SIZE: {len(fused_table)} states (Change: {len(fused_table) - initial_len})")

    try:
        print(f"Saving to {output_path} ... ", end="")
        with open(output_path, 'wb') as f: pickle.dump(fused_table, f)
        print("SUCCESS! ✅")
    except Exception as e:
        print(f"\nERROR Saving: {e}")

def _normalize_data(data: Any) -> Dict[str, Any]:
    if isinstance(data, dict):
        if 'moves' in data: return data
        return {"moves": data, "visits": 1}
    return {"moves": {}, "visits": 1}

if __name__ == "__main__":
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    MODEL_DIR = PROJECT_ROOT / "models"
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    
    red_files = [
        "q_table_red_final.pkl",
        "q_table_red_final_1.pkl",
        "q_table_red_final_2.pkl"
    ]

    blue_files = [
        "q_table_blue_final.pkl",
        "q_table_blue_final_1.pkl",
        "q_table_blue_final_2.pkl"
    ]
    
    FINAL_RED_MODEL = "q_table_red_ultimate.pkl"
    FINAL_BLUE_MODEL = "q_table_blue_ultimate.pkl"

    print("\nProcessing RED Team...")
    red_paths = [MODEL_DIR / filename for filename in red_files if (MODEL_DIR / filename).is_file()]
    if len(red_paths) >= 1:
        fuse_multiple_q_tables(red_paths, MODEL_DIR / FINAL_RED_MODEL, method=FUSION_METHOD)
    else:
        print("No Red files found!")

    print("\nProcessing BLUE Team...")
    blue_paths = [MODEL_DIR / filename for filename in blue_files if (MODEL_DIR / filename).is_file()]
    if len(blue_paths) >= 1:
        fuse_multiple_q_tables(blue_paths, MODEL_DIR / FINAL_BLUE_MODEL, method=FUSION_METHOD)
    else:
        print("No Blue files found!")
