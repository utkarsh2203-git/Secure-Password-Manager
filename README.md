# Secure Password Manager

A desktop password manager built with Python, CustomTkinter and SQLite.

## Features
- Register and log in with a master password (bcrypt-hashed)
- Vault key derived from the master password (PBKDF2-SHA256, 600k iterations), so stored passwords and notes are encrypted with Fernet
- Save, edit, delete and search entries
- Cryptographically secure password generator
- Live password strength meter, enforced for master passwords
- Copy to clipboard, auto-cleared after 30 seconds
- Timestamped database backups

## Setup
```bash
pip install -r requirements.txt
python app.py
```

## Project layout
| File | Purpose |
|---|---|
| app.py | Entry point, screen switching |
| login.py / register.py | Authentication screens |
| dashboard.py | Main vault UI |
| database.py | SQLite schema and queries (all scoped per user) |
| encryption.py | Key derivation and encryption |
| password_generator.py | Random password generation |
| password_strength.py | Strength scoring |
| backup.py | Backup and restore |
| test_*.py | Unit tests: `python -m unittest` |

## Security notes
- Website and username are stored in plaintext so they can be searched. Passwords and notes are encrypted.
- The master password cannot be recovered. If it is lost, the vault cannot be decrypted.
- Changing the master password is not implemented yet.
- Backups contain the encrypted vault and password hashes. Store them somewhere safe.
- Auto-lock after inactivity is not implemented yet.

## Migration from the earlier version
The users table gained a `salt` column and the old global `keys/secret.key` file is no longer used. Delete `database/password_manager.db` and the `keys/` folder, then register again.
