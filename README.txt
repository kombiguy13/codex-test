Pushup Logger (Quick Test App)
================================

Overview
- Simple command-line app to log daily pushups for up to 5 users.
- Stores credentials in a local text file (`users.txt`) with salted hashes.
- Stores per-user logs in `data/<username>.txt` (plain text). Each line has: `ISO_TIMESTAMP<TAB>COUNT`.

Requirements
- Python 3.8+ installed and available on PATH.

How to Run
1) Open a terminal in this folder.
2) CLI:  python pushups.py  (or double-click run_cli.bat)
3) First run: you will be prompted to create up to 5 users (username + password).
4) Log in with one of the users.
5) Use the menu to:
   - Log pushups (creates a timestamped entry)
   - Show today's total
   - Show recent history

Graphical UI (Tkinter)
- Run:  python gui_pushups.py  (PowerShell: use `python .\gui_pushups.py`)
- Or double-click: run_gui.bat
- If no users exist, a setup screen lets you create users (up to 5).
- Then use the Login screen to sign in and the main screen to log pushups, see today's total, and view recent history.

Data Files
- users.txt: username|salt_hex|hash_hex
- data/<username>.txt: ISO_TIMESTAMP<TAB>COUNT

Notes
- Passwords are stored as salted SHA-256 hashes (no plaintext).
- This is a local-only demo and not intended for production.
