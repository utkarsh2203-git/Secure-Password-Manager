import datetime
import glob
import os
import sqlite3

import database

BACKUP_DIR = os.path.join(database.BASE_DIR, "backups")


def create_backup(backup_dir=None) -> str:
    """Copies the database to a timestamped file using SQLite's safe online backup."""
    if not os.path.exists(database.DATABASE):
        raise FileNotFoundError("No database found to back up.")

    backup_dir = backup_dir or BACKUP_DIR
    os.makedirs(backup_dir, exist_ok=True)

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    dest = os.path.join(backup_dir, f"password_manager_{stamp}.db")

    src = sqlite3.connect(database.DATABASE)
    dst = sqlite3.connect(dest)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return dest


def list_backups(backup_dir=None):
    return sorted(glob.glob(os.path.join(backup_dir or BACKUP_DIR, "password_manager_*.db")))


def restore_backup(backup_path: str):
    """Overwrites the current database with the given backup file."""
    if not os.path.exists(backup_path):
        raise FileNotFoundError(backup_path)

    src = sqlite3.connect(backup_path)
    dst = sqlite3.connect(database.DATABASE)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
