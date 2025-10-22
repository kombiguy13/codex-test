import os
import sys
import hashlib
import secrets
from datetime import datetime, date
from getpass import getpass


APP_TITLE = "Pushup Logger"
MAX_USERS = 5
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_FILE = os.path.join(BASE_DIR, "users.txt")


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)


def _hash_password(password: str, salt_hex: str) -> str:
    return hashlib.sha256((salt_hex + password).encode("utf-8")).hexdigest()


def load_users():
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # username|salt_hex|hash_hex
            parts = line.split("|")
            if len(parts) != 3:
                continue
            username, salt_hex, hash_hex = parts
            users[username] = (salt_hex, hash_hex)
    return users


def save_user(username: str, salt_hex: str, hash_hex: str):
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{salt_hex}|{hash_hex}\n")


def count_existing_users() -> int:
    return len(load_users())


def prompt_create_users_if_needed():
    users = load_users()
    if users:
        return

    print(f"No users found. Let's create up to {MAX_USERS} users.")
    created = 0
    while created < MAX_USERS:
        # Require a non-empty, unique username
        while True:
            username = input("Enter username: ").strip()
            if not username:
                print("Username cannot be blank. Please try again.")
                continue
            if username in users:
                print("Username already exists. Choose another.")
                continue
            break

        # Collect and confirm password
        while True:
            pwd1 = getpass("Enter password: ")
            pwd2 = getpass("Confirm password: ")
            if pwd1 != pwd2:
                print("Passwords do not match. Try again.")
                continue
            if not pwd1:
                print("Password cannot be empty.")
                continue
            break

        salt_hex = secrets.token_hex(16)
        hash_hex = _hash_password(pwd1, salt_hex)
        save_user(username, salt_hex, hash_hex)
        users[username] = (salt_hex, hash_hex)
        created += 1
        print(f"User '{username}' created ({created}/{MAX_USERS}).")

        if created >= MAX_USERS:
            break

        # Ask whether to create another user
        while True:
            more = input("Create another user? (Y/N): ").strip().lower()
            if more in ("y", "yes"):
                break  # continue outer while
            if more in ("n", "no"):
                created = MAX_USERS  # force exit of outer loop
                break
            print("Please enter Y or N.")

    if not users:
        print("No users created. Exiting.")
        sys.exit(0)


def login():
    users = load_users()
    if not users:
        print("No users configured.")
        return None
    for _ in range(3):
        username = input("Username: ").strip()
        password = getpass("Password: ")
        rec = users.get(username)
        if not rec:
            print("Invalid credentials.")
            continue
        salt_hex, hash_hex = rec
        if _hash_password(password, salt_hex) == hash_hex:
            print(f"Logged in as {username}.")
            return username
        print("Invalid credentials.")
    print("Too many failed attempts.")
    return None


def user_data_file(username: str) -> str:
    safe = "".join(c for c in username if c.isalnum() or c in ("-", "_"))
    if not safe:
        safe = "user"
    return os.path.join(DATA_DIR, f"{safe}.txt")


def log_pushups(username: str):
    while True:
        raw = input("Enter number of pushups (or blank to cancel): ").strip()
        if raw == "":
            return
        if not raw.isdigit() or int(raw) <= 0:
            print("Please enter a positive integer.")
            continue
        count = int(raw)
        ts = datetime.now().isoformat(timespec="seconds")
        path = user_data_file(username)
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{ts}\t{count}\n")
        print(f"Logged {count} pushups at {ts}.")
        return


def read_entries(username: str):
    path = user_data_file(username)
    entries = []
    if not os.path.exists(path):
        return entries
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ts_str, count_str = line.split("\t", 1)
                entries.append((ts_str, int(count_str)))
            except Exception:
                continue
    return entries


def show_today_total(username: str):
    entries = read_entries(username)
    today_str = date.today().isoformat()
    total = 0
    for ts_str, cnt in entries:
        if ts_str.startswith(today_str):
            total += cnt
    print(f"Today's total for {username}: {total} pushups")


def show_history(username: str, limit: int = 20):
    entries = read_entries(username)
    if not entries:
        print("No entries yet.")
        return
    print(f"Last {min(limit, len(entries))} entries for {username}:")
    for ts_str, cnt in entries[-limit:]:
        print(f"  {ts_str}  ->  {cnt}")


def main_menu(username: str):
    while True:
        print()
        print("Select an option:")
        print("  1) Log pushups")
        print("  2) Show today's total")
        print("  3) Show history")
        print("  4) Logout")
        choice = input("> ").strip()
        if choice == "1":
            log_pushups(username)
        elif choice == "2":
            show_today_total(username)
        elif choice == "3":
            show_history(username)
        elif choice == "4":
            print("Logging out...")
            return
        else:
            print("Invalid choice. Try again.")


def main():
    print(f"=== {APP_TITLE} ===")
    ensure_dirs()
    prompt_create_users_if_needed()
    user = login()
    if not user:
        return
    main_menu(user)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting.")
