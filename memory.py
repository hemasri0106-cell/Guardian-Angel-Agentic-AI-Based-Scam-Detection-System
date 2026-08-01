import sqlite3
import os

DB_PATH = "guardian_memory.db"

def init_db():
    """Initialize the SQLite database and create the expected table."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scam_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT,
                scam_type TEXT,
                risk_score INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

def process_memory(message: str, scam_type: str, current_risk_score: int) -> dict:
    """
    Checks history to calculate memory score and inserts the new record.
    Returns the memory context dictionary.
    """
    init_db()
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # 1. Count past scams with the same scam_type
        # (Assuming 'None' or empty scam_type means no scam was detected, so we might want to skip scoring if it's 'None',
        #  but the prompt states simple rules: '+20 if same scam_type seen before'.
        #  We will apply it directly based on string match).
        cursor.execute("SELECT COUNT(*) FROM scam_history WHERE scam_type = ?", (scam_type,))
        same_type_count = cursor.fetchone()[0]
        
        # 2. Count total past scams
        cursor.execute("SELECT COUNT(*) FROM scam_history")
        total_count = cursor.fetchone()[0]
        
        memory_score = 0
        repeat_flag = False
        
        if scam_type and scam_type.lower() != "none":
            if same_type_count > 0:
                memory_score += 20
                repeat_flag = True
                
            if total_count > 3:
                memory_score += 30
                
            memory_score = min(memory_score, 100)
            
            # Insert current scam record into history
            cursor.execute(
                "INSERT INTO scam_history (message, scam_type, risk_score) VALUES (?, ?, ?)",
                (message, scam_type, current_risk_score)
            )
            conn.commit()
        
    return {
        "past_scam_count": total_count,
        "repeat_flag": repeat_flag,
        "memory_score": memory_score
    }
