
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "scamguard.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                rule_score INTEGER,
                rule_verdict TEXT,
                ml_label TEXT,
                ml_probability REAL,
                ai_label TEXT,
                final_verdict TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

    print("ScamGuard database initialized successfully!")


def save_scan(result, source):
    rules = result.get("rules", {})
    ml = result.get("ml", {})
    ai = result.get("ai", {})

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            INSERT INTO scan_history (
                source,
                rule_score,
                rule_verdict,
                ml_label,
                ml_probability,
                ai_label,
                final_verdict
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            source,
            rules.get("score"),
            rules.get("verdict"),
            ml.get("label"),
            ml.get("probability"),
            ai.get("label"),
            result["final_verdict"]
        ))

        conn.commit()

        return cursor.lastrowid


def get_stats():
    with sqlite3.connect(DB_PATH) as conn:

        total = conn.execute("""
            SELECT COUNT(*) FROM scan_history
        """).fetchone()[0]

        threats = conn.execute("""
            SELECT COUNT(*) FROM scan_history
            WHERE final_verdict = 'LIKELY SCAM'
            OR final_verdict LIKE 'SUSPICIOUS%'
        """).fetchone()[0]

        safe = conn.execute("""
            SELECT COUNT(*) FROM scan_history
            WHERE final_verdict = 'Looks safe'
        """).fetchone()[0]

        website = conn.execute("""
            SELECT COUNT(*) FROM scan_history
            WHERE source = 'website'
        """).fetchone()[0]

        telegram = conn.execute("""
            SELECT COUNT(*) FROM scan_history
            WHERE source = 'telegram'
        """).fetchone()[0]

        return {
            "total_scans": total,
            "threat_scans": threats,
            "safe_scans": safe,
            "inconclusive_scans": total - threats - safe,
            "website_scans": website,
            "telegram_scans": telegram
        }


def safe_save_scan(result, source):
    try:
        return save_scan(result, source)

    except sqlite3.Error as error:
        print(f"Database storage error: {error}")
        return None


if __name__ == "__main__":
    init_db() 
