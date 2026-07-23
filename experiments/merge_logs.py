"""
Log Merger Script
-----------------
Merges multiple training log CSVs into a single continuous file.
Automatically adjusts 'Episode' numbers to create a seamless timeline.
"""
import pandas as pd
import os

# --- Configuration ---
# List your log files here in the order they were generated
LOG_FILES = [
    "training_log.csv",    # First 10M
    "training_log_1.csv"   # Second 10M
]
OUTPUT_FILE = "training_log_merged.csv"

def merge_logs():
    base_path = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_path, OUTPUT_FILE)
    
    merged_df = pd.DataFrame()
    cumulative_episodes = 0
    
    print(f"Starting merge process...")

    for filename in LOG_FILES:
        file_path = os.path.join(base_path, filename)
        
        if not os.path.exists(file_path):
            print(f"Warning: File not found: {filename}. Skipping.")
            continue
            
        print(f"Processing {filename}...")
        try:
            df = pd.read_csv(file_path)
            
            # If this is not the first file, shift the Episode numbers
            if cumulative_episodes > 0:
                # Assuming the new file starts at 0 or 1, shift it by the previous max
                # We subtract the min to normalize it to 0-based offset, then add cumulative
                df['Episode'] = df['Episode'] - df['Episode'].min() + 1 + cumulative_episodes
            
            # Update cumulative episodes count
            if not df.empty:
                cumulative_episodes = df['Episode'].max()
            
            # Append to master dataframe
            merged_df = pd.concat([merged_df, df], ignore_index=True)
            
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    # --- Save Merged Data ---
    if not merged_df.empty:
        merged_df.to_csv(output_path, index=False)
        print(f"\nSuccessfully merged {len(merged_df)} rows.")
        print(f"Total Episodes covered: {merged_df['Episode'].max()}")
        print(f"Saved to: {output_path}")
    else:
        print("No data was merged.")

if __name__ == "__main__":
    merge_logs()