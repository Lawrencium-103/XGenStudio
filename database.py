import sqlite3
import os

DB_PATH = "xgen_studio.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Table for valid access codes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS access_codes (
        code TEXT PRIMARY KEY,
        is_active INTEGER DEFAULT 1
    )
    """)
    # Table for app settings (e.g., is_unlocked)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)
    # Seed an initial access code if none exist
    cursor.execute("SELECT COUNT(*) FROM access_codes")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO access_codes (code) VALUES ('XGEN-VIRAL-2026')")
        cursor.execute("INSERT INTO access_codes (code) VALUES ('ADMIN-LAWRENCE')")
    
    conn.commit()
    conn.close()

def is_app_unlocked():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = 'is_unlocked'")
    result = cursor.fetchone()
    conn.close()
    return result is not None and result[0] == '1'

def unlock_app():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('is_unlocked', '1')")
    conn.commit()
    conn.close()

def validate_code(code):
    if not code:
        return False
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT is_active FROM access_codes WHERE code = ?", (code,))
    result = cursor.fetchone()
    conn.close()
    return result is not None and result[0] == 1

def add_access_code(code):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO access_codes (code) VALUES (?)", (code,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# Initialize on import
init_db()
