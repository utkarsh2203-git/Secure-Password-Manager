Secure Password Manager

A local desktop password manager built with Python, CustomTkinter and SQLite. Your passwords are encrypted with a key derived from your master password, which never leaves your machine.

Features
Accounts: register and log in with a master password
Encrypted vault: passwords and notes are encrypted with Fernet, using a key derived from your master password
Entry management: save, edit, delete and search entries
Password generator: cryptographically secure random passwords using Python's secrets module
Strength meter: live feedback while typing; weak master passwords are rejected at registration
Clipboard safety: copied passwords are cleared from the clipboard after 30 seconds
Backups: timestamped copies of the database, created with SQLite's online backup API
Security Design
Layer	Method
Login verification	bcrypt hash of the master password
Vault key	PBKDF2-HMAC-SHA256, 600,000 iterations, per-user random salt
Stored secrets	Fernet (AES-128-CBC with HMAC-SHA256)
Key storage	Never written to disk; held in memory for the logged-in session only
Data isolation	Every database query is scoped to the logged-in user ID
Error messages	Same message for unknown username and wrong password

A stolen password_manager.db file does not expose saved passwords without the master password.

Stored in plaintext: website and username, so they can be searched. Passwords and notes are always encrypted.

Requirements
Python 3
The packages listed in requirements.txt:
customtkinter
bcrypt
cryptography
pyperclip
pillow
Installation
bash
git clone https://github.com/<your-username>/secure-password-manager.git
cd secure-password-manager
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
Usage
bash
python app.py
Click Create an account and register with a username, email and a strong master password.
Log in with the same credentials.
Add entries with Save Password. Use Generate Password to create a random one.
Use the search box to filter by website or username.
Click Copy to put a password on the clipboard. It is cleared automatically after 30 seconds.
Click Backup to save a timestamped copy of the database to the backups/ folder.

Your master password cannot be recovered. If you forget it, the vault cannot be decrypted.

Running Tests
bash
python -m unittest test_encryption test_password_tools test_database

The tests cover encryption round-trips and tamper detection, password generation and strength scoring, per-user data isolation, and backups. They use temporary databases, so your real data is never touched.

Project Structure
secure_password_manager/
├── app.py                  # Entry point and screen switching
├── login.py                # Login screen
├── register.py             # Registration screen
├── dashboard.py            # Main vault interface
├── database.py             # SQLite schema and queries
├── encryption.py           # Key derivation and Fernet encryption
├── password_generator.py   # Random password generation
├── password_strength.py    # Password strength scoring
├── backup.py               # Database backup and restore
├── test_encryption.py
├── test_password_tools.py
├── test_database.py
├── requirements.txt
└── README.md

Runtime folders database/ and backups/ are created automatically.

Known Limitations
Changing the master password is not yet supported.
There is no auto-lock after inactivity.
There is no password recovery. Losing the master password means losing the vault.
Backups contain the encrypted vault and the bcrypt hash. Store them somewhere secure.
Restore is available in code (backup.restore_backup) but has no button in the interface yet.
The GUI has been tested through unit tests of the logic only. Please report any display issues.
