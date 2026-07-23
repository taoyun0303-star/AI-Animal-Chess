"""
Database Module
---------------
Handles all database operations for the Animal Chess project, including
creating tables, inserting game records, and utility functions for
importing data from legacy CSV files.
"""

import sqlite3
import datetime
import csv
import os
from pathlib import Path
from typing import Optional, Tuple

# --- Constants ---
PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "animal_chess.db"
LEGACY_DB_PATH = PROJECT_ROOT / "animal_chess.db"
DB_PATH_ENV = "ANIMALCHESS_DB_PATH"
CSV_NAME = "ai_test_results.csv"  # Legacy CSV for one-time import


def get_database_path() -> Path:
    """Return the configured database path while preserving existing local data."""
    configured_path = os.environ.get(DB_PATH_ENV)
    if configured_path:
        return Path(configured_path).expanduser().resolve()

    # Preserve an existing pre-refactor database instead of silently creating a
    # new empty one. Fresh clones use the ignored data/ directory.
    if LEGACY_DB_PATH.exists() and not DEFAULT_DB_PATH.exists():
        return LEGACY_DB_PATH
    return DEFAULT_DB_PATH

def connect_db() -> Optional[sqlite3.Connection]:
    """
    Establishes a connection to the SQLite database.

    Returns:
        A sqlite3.Connection object or None if connection fails.
    """
    try:
        database_path = get_database_path()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(database_path)
    except sqlite3.Error as e:
        print(f"Database connection failed: {e}")
        return None

def create_table(conn: sqlite3.Connection):
    """
    Creates the 'battles' table if it does not already exist.

    Args:
        conn: The active sqlite3.Connection object.
    """
    try:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS battles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            player1_type TEXT NOT NULL,
            player2_type TEXT NOT NULL,
            ai1_algorithm TEXT,
            ai1_difficulty TEXT,
            ai2_algorithm TEXT,
            ai2_difficulty TEXT,
            winner TEXT NOT NULL,
            total_turns INTEGER NOT NULL,
            avg_time_ai1 REAL,
            avg_time_ai2 REAL
        );
        """)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Failed to create table: {e}")

def add_battle_record(battle_data: Tuple):
    """
    Connects to the DB, inserts a single battle record, and closes the connection.
    This is the primary function for external modules to call.

    Args:
        battle_data: A tuple containing the record details in order.
            (timestamp, p1_type, p2_type, ai1_algo, ai1_diff, 
             ai2_algo, ai2_diff, winner, turns, avg_time1, avg_time2)
    """
    conn = connect_db()
    if not conn:
        return

    create_table(conn)

    sql_insert = """
    INSERT INTO battles (
        timestamp, player1_type, player2_type, 
        ai1_algorithm, ai1_difficulty, ai2_algorithm, ai2_difficulty,
        winner, total_turns, avg_time_ai1, avg_time_ai2
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql_insert, battle_data)
        conn.commit()
        print("A new battle record has been successfully written to the database.")
    except sqlite3.Error as e:
        print(f"Failed to write to database: {e}")
    finally:
        if conn:
            conn.close()

def import_from_csv(filename: str):
    """
    Utility function to import legacy battle records from a CSV file.
    This is intended for one-time use.
    """
    conn = connect_db()
    if not conn:
        return
    
    create_table(conn)
    
    try:
        with open(filename, 'r', encoding='utf-8') as csvfile:
            csv_reader = csv.reader(csvfile)
            next(csv_reader)  # Skip header row
            
            print(f"Starting data import from '{filename}'...")
            count = 0
            for row in csv_reader:
                # This assumes a fixed structure from the old CSV file
                data_to_insert = (
                    datetime.datetime.now().isoformat(), 
                    'ai', 'ai', 
                    'negamax', row[1], 
                    'negamax', row[2], 
                    row[3], int(row[4]), 
                    float(row[5]), float(row[6])
                )
                
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO battles (
                        timestamp, player1_type, player2_type, 
                        ai1_algorithm, ai1_difficulty, ai2_algorithm, ai2_difficulty,
                        winner, total_turns, avg_time_ai1, avg_time_ai2
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """, data_to_insert)
                count += 1
            
            conn.commit()
            print(f"Successfully imported {count} battle records.")
    except Exception as e:
        print(f"An error occurred during CSV import: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    # When this script is run directly, it attempts to import from the CSV.
    # This is a utility feature.
    print("Running database utility: Importing from CSV...")
    import_from_csv(CSV_NAME)
    print("Database operation complete.")
