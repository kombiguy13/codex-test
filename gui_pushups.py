import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date

# Reuse the storage and helpers from the CLI implementation
import pushups as backend


def today_total(entries):
    today_str = date.today().isoformat()
    return sum(cnt for ts, cnt in entries if ts.startswith(today_str))


class SetupFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.users = backend.load_users()

        self.columnconfigure(1, weight=1)

        ttk.Label(self, text=f"No users found. Create up to {backend.MAX_USERS} users.", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        ttk.Label(self, text="Username").grid(row=1, column=0, sticky="w")
        self.username_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.username_var).grid(row=1, column=1, sticky="ew", padx=(8, 0))

        ttk.Label(self, text="Password").grid(row=2, column=0, sticky="w", pady=(6, 0))
        self.password_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.password_var, show="*").grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(6, 0))

        ttk.Label(self, text="Confirm Password").grid(row=3, column=0, sticky="w", pady=(6, 0))
        self.password2_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.password2_var, show="*").grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=(6, 0))

        self.status_var = tk.StringVar(value="0 users created")
        ttk.Label(self, textvariable=self.status_var).grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))

        btns = ttk.Frame(self)
        btns.grid(row=5, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(btns, text="Create User", command=self.create_user).grid(row=0, column=0, padx=(0, 8))
        self.finish_btn = ttk.Button(btns, text="Finish", command=self.finish)
        self.finish_btn.grid(row=0, column=1)

        self.update_status()

    def update_status(self):
        count = len(self.users)
        self.status_var.set(f"{count} user(s) created")
        if count >= backend.MAX_USERS:
            self.finish_btn.state(["!disabled"])
        else:
            # Enabled only if at least one user exists
            if count >= 1:
                self.finish_btn.state(["!disabled"])
            else:
                self.finish_btn.state(["disabled"])

    def create_user(self):
        username = self.username_var.get().strip()
        pwd1 = self.password_var.get()
        pwd2 = self.password2_var.get()

        if not username:
            messagebox.showerror("Error", "Username cannot be blank.")
            return
        if username in self.users:
            messagebox.showerror("Error", "Username already exists.")
            return
        if not pwd1:
            messagebox.showerror("Error", "Password cannot be blank.")
            return
        if pwd1 != pwd2:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        if len(self.users) >= backend.MAX_USERS:
            messagebox.showinfo("Limit reached", f"Maximum of {backend.MAX_USERS} users created.")
            return

        salt_hex = backend.secrets.token_hex(16)
        hash_hex = backend._hash_password(pwd1, salt_hex)
        backend.save_user(username, salt_hex, hash_hex)
        self.users[username] = (salt_hex, hash_hex)

        # Clear fields for next entry
        self.username_var.set("")
        self.password_var.set("")
        self.password2_var.set("")
        self.update_status()
        messagebox.showinfo("Success", f"User '{username}' created.")

    def finish(self):
        if not self.users:
            messagebox.showerror("Error", "Please create at least one user.")
            return
        self.app.show_login()


class LoginFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="Login", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        ttk.Label(self, text="Username").grid(row=1, column=0, sticky="w")
        self.username_var = tk.StringVar()
        self.username_combo = ttk.Combobox(self, textvariable=self.username_var, values=self.get_usernames(), state="readonly")
        self.username_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0))
        if self.username_combo["values"]:
            self.username_combo.current(0)

        ttk.Label(self, text="Password").grid(row=2, column=0, sticky="w", pady=(6, 0))
        self.password_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.password_var, show="*").grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(6, 0))

        btns = ttk.Frame(self)
        btns.grid(row=3, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(btns, text="Login", command=self.login).grid(row=0, column=0, padx=(0, 8))
        self.add_btn = ttk.Button(btns, text="Add User", command=self.add_user)
        self.add_btn.grid(row=0, column=1)

        self.update_add_btn()

    def get_usernames(self):
        return list(backend.load_users().keys())

    def update_add_btn(self):
        if len(self.get_usernames()) >= backend.MAX_USERS:
            self.add_btn.state(["disabled"])
        else:
            self.add_btn.state(["!disabled"])

    def refresh_users(self):
        names = self.get_usernames()
        self.username_combo["values"] = names
        if names:
            self.username_combo.current(0)
        self.update_add_btn()

    def login(self):
        users = backend.load_users()
        username = self.username_var.get().strip()
        password = self.password_var.get()
        rec = users.get(username)
        if not rec:
            messagebox.showerror("Login failed", "Invalid credentials.")
            return
        salt_hex, hash_hex = rec
        if backend._hash_password(password, salt_hex) != hash_hex:
            messagebox.showerror("Login failed", "Invalid credentials.")
            return
        self.app.login_success(username)

    def add_user(self):
        self.app.show_setup()


class MainFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app

        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        self.header_var = tk.StringVar(value="")
        ttk.Label(self, textvariable=self.header_var, font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

        # Log entry controls
        log_frame = ttk.Frame(self)
        log_frame.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        log_frame.columnconfigure(1, weight=1)
        ttk.Label(log_frame, text="Pushups").grid(row=0, column=0, sticky="w")
        self.count_var = tk.StringVar()
        ttk.Entry(log_frame, textvariable=self.count_var).grid(row=0, column=1, sticky="ew", padx=(8, 8))
        ttk.Button(log_frame, text="Log", command=self.log_pushups).grid(row=0, column=2)

        # Today total
        self.today_var = tk.StringVar(value="Today's total: 0")
        ttk.Label(self, textvariable=self.today_var).grid(row=2, column=0, sticky="w", pady=(8, 0))

        # History list
        hist_frame = ttk.Frame(self)
        hist_frame.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        ttk.Label(hist_frame, text="History (latest 50)").grid(row=0, column=0, sticky="w")
        ttk.Button(hist_frame, text="Refresh", command=self.refresh).grid(row=0, column=1, sticky="e")

        list_frame = ttk.Frame(self)
        list_frame.grid(row=4, column=0, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        self.listbox = tk.Listbox(list_frame, height=12)
        self.listbox.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.listbox.configure(yscrollcommand=sb.set)

        # Bottom bar
        bottom = ttk.Frame(self)
        bottom.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        bottom.columnconfigure(0, weight=1)
        ttk.Button(bottom, text="Logout", command=self.app.show_login).grid(row=0, column=1, sticky="e")

    def on_show(self):
        user = self.app.current_user
        self.header_var.set(f"Welcome, {user}")
        self.refresh()

    def refresh(self):
        user = self.app.current_user
        entries = backend.read_entries(user)
        tot = today_total(entries)
        self.today_var.set(f"Today's total: {tot}")
        # show last 50 entries
        self.listbox.delete(0, tk.END)
        for ts, cnt in entries[-50:]:
            self.listbox.insert(tk.END, f"{ts} -> {cnt}")

    def log_pushups(self):
        user = self.app.current_user
        raw = self.count_var.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror("Invalid input", "Please enter a positive integer.")
            return
        count = int(raw)
        ts = datetime.now().isoformat(timespec="seconds")
        path = backend.user_data_file(user)
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{ts}\t{count}\n")
        self.count_var.set("")
        self.refresh()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pushup Logger")
        self.geometry("520x480")
        backend.ensure_dirs()

        self.current_user = None

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=12, pady=12)
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        self.frames = {}
        for F in (SetupFrame, LoginFrame, MainFrame):
            frame = F(container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Decide initial screen
        if backend.load_users():
            self.show_login()
        else:
            self.show_setup()

    def show_frame(self, name):
        frame = self.frames[name]
        frame.tkraise()
        # Notify frame when shown
        if hasattr(frame, "on_show"):
            frame.on_show()
        if name == "LoginFrame":
            frame.refresh_users()

    def show_setup(self):
        self.show_frame("SetupFrame")

    def show_login(self):
        self.current_user = None
        self.show_frame("LoginFrame")

    def login_success(self, username):
        self.current_user = username
        self.show_frame("MainFrame")


if __name__ == "__main__":
    app = App()
    app.mainloop()

