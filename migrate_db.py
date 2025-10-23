#!/usr/bin/env python3
"""
Database migration script for adding real trading support
"""
import sqlite3
import sys
from datetime import datetime

def migrate_database(db_path: str = 'trading_bot.db'):
    """Migrate existing database to support real trading"""

    print(f"[INFO] Starting database migration: {db_path}")

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Check if trading_mode column exists
        cursor.execute("PRAGMA table_info(models)")
        columns = [row[1] for row in cursor.fetchall()]

        # Add new columns to models table if they don't exist
        new_columns = [
            ('trading_mode', 'TEXT DEFAULT \'simulation\''),
            ('exchange_name', 'TEXT'),
            ('exchange_api_key', 'TEXT'),
            ('exchange_api_secret', 'TEXT'),
            ('trading_enabled', 'BOOLEAN DEFAULT 0'),
            ('max_trade_amount', 'REAL DEFAULT 1000')
        ]

        for column_name, column_def in new_columns:
            if column_name not in columns:
                print(f"[INFO] Adding column: {column_name}")
                cursor.execute(f'ALTER TABLE models ADD COLUMN {column_name} {column_def}')
            else:
                print(f"[INFO] Column {column_name} already exists")

        # Create exchange_trades table if it doesn't exist
        cursor.execute('''
            SELECT name FROM sqlite_master WHERE type='table' AND name='exchange_trades'
        ''')
        if not cursor.fetchone():
            print("[INFO] Creating exchange_trades table")
            cursor.execute('''
                CREATE TABLE exchange_trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_id INTEGER NOT NULL,
                    exchange_name TEXT NOT NULL,
                    exchange_order_id TEXT,
                    coin TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    price REAL NOT NULL,
                    executed_price REAL,
                    status TEXT DEFAULT 'pending',
                    error_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    executed_at TIMESTAMP,
                    FOREIGN KEY (model_id) REFERENCES models(id)
                )
            ''')
        else:
            print("[INFO] exchange_trades table already exists")

        conn.commit()
        conn.close()

        print(f"[SUCCESS] Database migration completed: {db_path}")
        return True

    except Exception as e:
        print(f"[ERROR] Migration failed: {e}")
        return False

def backup_database(db_path: str = 'trading_bot.db'):
    """Create backup before migration"""
    import shutil
    from pathlib import Path

    backup_path = f"{db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    try:
        shutil.copy2(db_path, backup_path)
        print(f"[INFO] Database backed up to: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"[ERROR] Backup failed: {e}")
        return None

if __name__ == '__main__':
    db_path = sys.argv[1] if len(sys.argv) > 1 else 'trading_bot.db'

    # Create backup
    backup_path = backup_database(db_path)
    if not backup_path:
        print("[ERROR] Backup failed, aborting migration")
        sys.exit(1)

    # Perform migration
    success = migrate_database(db_path)

    if success:
        print("[SUCCESS] Migration completed successfully")
        print(f"[INFO] Original database backed up to: {backup_path}")
    else:
        print("[ERROR] Migration failed")
        print("[INFO] You can restore from backup if needed")
        sys.exit(1)