"""
Union Trust Bank - Tkinter desktop banking app
Uses the same data.json format as the original console program.
Run:  python bank_ui.py
"""
import json
import os
import random
import string
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

# --------------------------------------------------------------------------
# Theme
# --------------------------------------------------------------------------
NAVY = "#0B2545"
NAVY_DARK = "#081B33"
BLUE = "#1D4ED8"
BLUE_HOVER = "#1E40AF"
GOLD = "#C9A227"
BG = "#F3F6FB"
WHITE = "#FFFFFF"
TEXT = "#1F2937"
MUTED = "#6B7280"
BORDER = "#D1D5DB"
GREEN = "#15803D"
GREEN_HOVER = "#166534"
RED = "#B91C1C"
RED_HOVER = "#991B1B"

FONT = "Segoe UI"
BANK_NAME = "UNION TRUST BANK"
DEPOSIT_LIMIT = 10000

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


# --------------------------------------------------------------------------
# Data layer (same rules as the original console code)
# --------------------------------------------------------------------------
class Bank:
    data = []

    @classmethod
    def load(cls):
        try:
            with open(DB_FILE, "r") as fs:
                cls.data = json.loads(fs.read())
        except FileNotFoundError:
            cls.data = []
        except Exception as err:
            messagebox.showwarning("Data error", f"Could not read data.json:\n{err}")
            cls.data = []

    @classmethod
    def save(cls):
        with open(DB_FILE, "w") as fs:
            fs.write(json.dumps(cls.data, indent=2))

    @classmethod
    def generate_account_no(cls):
        existing = {u["accountNo."] for u in cls.data}
        while True:
            digits = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()", k=2)
            acc = digits + alpha + special
            random.shuffle(acc)
            acc = "".join(acc)
            if acc not in existing:
                return acc

    @classmethod
    def find(cls, account_no, pin):
        try:
            pin = int(pin)
        except (TypeError, ValueError):
            return None
        for u in cls.data:
            if u["accountNo."] == account_no and u["pin"] == pin:
                return u
        return None


def money(value):
    return f"\u20b9 {value:,.2f}"


# --------------------------------------------------------------------------
# Reusable widgets
# --------------------------------------------------------------------------
class HoverButton(tk.Button):
    def __init__(self, master, text, command, bg=BLUE, hover=BLUE_HOVER,
                 fg=WHITE, **kw):
        super().__init__(
            master, text=text, command=command, bg=bg, fg=fg,
            activebackground=hover, activeforeground=fg, relief="flat",
            bd=0, cursor="hand2", font=(FONT, 11, "bold"), padx=18, pady=9, **kw)
        self._bg, self._hover = bg, hover
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class Field(tk.Frame):
    """Label + bordered entry."""

    def __init__(self, master, label, show=None, value="", bg=WHITE, width=34):
        super().__init__(master, bg=bg)
        tk.Label(self, text=label, bg=bg, fg=MUTED,
                 font=(FONT, 9, "bold")).pack(anchor="w")
        self.var = tk.StringVar(value=value)
        self.entry = tk.Entry(
            self, textvariable=self.var, show=show, font=(FONT, 12),
            relief="flat", bg=WHITE, fg=TEXT, insertbackground=TEXT,
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=BLUE, width=width)
        self.entry.pack(fill="x", ipady=7, pady=(3, 0))

    def get(self):
        return self.var.get().strip()

    def set(self, v):
        self.var.set(v)

    def clear(self):
        self.var.set("")


def card(master, **kw):
    return tk.Frame(master, bg=WHITE, highlightthickness=1,
                    highlightbackground=BORDER, **kw)


# --------------------------------------------------------------------------
# Login screen
# --------------------------------------------------------------------------
class LoginFrame(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app = app

        left = tk.Frame(self, bg=NAVY, width=430)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="\U0001F3E6", bg=NAVY, fg=GOLD,
                 font=(FONT, 56)).pack(pady=(150, 5))
        tk.Label(left, text=BANK_NAME, bg=NAVY, fg=WHITE,
                 font=(FONT, 22, "bold")).pack()
        tk.Frame(left, bg=GOLD, height=3, width=70).pack(pady=12)
        tk.Label(left, text="Secure. Simple. Trusted.", bg=NAVY, fg="#B8C4D9",
                 font=(FONT, 12)).pack()
        tk.Label(left, text="\u00a9 Union Trust Bank. All rights reserved.",
                 bg=NAVY, fg="#7F8FAA", font=(FONT, 9)).pack(side="bottom", pady=18)

        right = tk.Frame(self, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        box = card(right)
        box.place(relx=0.5, rely=0.5, anchor="center")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(padx=45, pady=40)

        tk.Label(inner, text="Welcome back", bg=WHITE, fg=NAVY,
                 font=(FONT, 22, "bold")).pack(anchor="w")
        tk.Label(inner, text="Sign in to access your account", bg=WHITE,
                 fg=MUTED, font=(FONT, 11)).pack(anchor="w", pady=(2, 22))

        self.acc = Field(inner, "ACCOUNT NUMBER")
        self.acc.pack(fill="x", pady=(0, 14))
        self.pin = Field(inner, "4-DIGIT PIN", show="\u2022")
        self.pin.pack(fill="x", pady=(0, 22))
        self.pin.entry.bind("<Return>", lambda e: self.login())

        HoverButton(inner, "Sign In", self.login).pack(fill="x")

        tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", pady=22)
        row = tk.Frame(inner, bg=WHITE)
        row.pack()
        tk.Label(row, text="New to Union Trust?", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).pack(side="left")
        link = tk.Label(row, text=" Open an account", bg=WHITE, fg=BLUE,
                        font=(FONT, 10, "bold"), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: app.show("register"))

    def reset(self):
        self.acc.clear()
        self.pin.clear()
        self.acc.entry.focus_set()

    def login(self):
        user = Bank.find(self.acc.get(), self.pin.get())
        if not user:
            messagebox.showerror("Sign in failed",
                                 "Invalid account number or PIN.")
            return
        self.app.current_user = user
        self.app.show("dashboard")


# --------------------------------------------------------------------------
# Registration screen
# --------------------------------------------------------------------------
class RegisterFrame(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app = app

        top = tk.Frame(self, bg=NAVY, height=70)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="\U0001F3E6  " + BANK_NAME, bg=NAVY, fg=WHITE,
                 font=(FONT, 16, "bold")).pack(side="left", padx=30)

        box = card(self)
        box.place(relx=0.5, rely=0.55, anchor="center")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(padx=50, pady=32)

        tk.Label(inner, text="Open a new account", bg=WHITE, fg=NAVY,
                 font=(FONT, 20, "bold")).grid(row=0, column=0, columnspan=2,
                                               sticky="w")
        tk.Label(inner, text="You must be 18 or older. PIN must be exactly 4 digits.",
                 bg=WHITE, fg=MUTED, font=(FONT, 10)).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(2, 20))

        self.name = Field(inner, "FULL NAME", width=28)
        self.age = Field(inner, "AGE", width=28)
        self.contact = Field(inner, "CONTACT NUMBER (10 digits)", width=28)
        self.email = Field(inner, "EMAIL ID", width=28)
        self.pin = Field(inner, "CREATE 4-DIGIT PIN", show="\u2022", width=28)
        self.pin2 = Field(inner, "CONFIRM PIN", show="\u2022", width=28)

        self.name.grid(row=2, column=0, padx=(0, 14), pady=7, sticky="ew")
        self.age.grid(row=2, column=1, pady=7, sticky="ew")
        self.contact.grid(row=3, column=0, padx=(0, 14), pady=7, sticky="ew")
        self.email.grid(row=3, column=1, pady=7, sticky="ew")
        self.pin.grid(row=4, column=0, padx=(0, 14), pady=7, sticky="ew")
        self.pin2.grid(row=4, column=1, pady=7, sticky="ew")

        btns = tk.Frame(inner, bg=WHITE)
        btns.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        HoverButton(btns, "Create Account", self.create).pack(side="left")
        HoverButton(btns, "Back to Sign In", lambda: app.show("login"),
                    bg="#E5E7EB", hover="#D1D5DB", fg=TEXT).pack(side="left", padx=10)

    def reset(self):
        for f in (self.name, self.age, self.contact, self.email, self.pin, self.pin2):
            f.clear()
        self.name.entry.focus_set()

    def create(self):
        name, age, contact = self.name.get(), self.age.get(), self.contact.get()
        email, pin, pin2 = self.email.get(), self.pin.get(), self.pin2.get()

        if not all([name, age, contact, email, pin, pin2]):
            return messagebox.showwarning("Missing details", "Please fill in all fields.")
        if not age.isdigit():
            return messagebox.showwarning("Invalid age", "Age must be a number.")
        if int(age) < 18:
            return messagebox.showerror("Not eligible",
                                        "Bank account cannot be created (under 18).")
        if not (contact.isdigit() and len(contact) == 10):
            return messagebox.showwarning("Invalid contact",
                                          "Contact must be a 10-digit number.")
        if "@" not in email or "." not in email.split("@")[-1]:
            return messagebox.showwarning("Invalid email", "Enter a valid email address.")
        if not (pin.isdigit() and len(pin) == 4):
            return messagebox.showerror("Invalid PIN", "PIN must be exactly 4 digits.")
        if pin != pin2:
            return messagebox.showerror("PIN mismatch", "The two PINs do not match.")

        info = {
            "name": name,
            "age": int(age),
            "contact": int(contact),
            "email": email,
            "pin": int(pin),
            "accountNo.": Bank.generate_account_no(),
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.save()
        messagebox.showinfo(
            "Account created",
            f"Bank account created successfully!\n\n"
            f"Name: {name}\nAccount No.: {info['accountNo.']}\n\n"
            f"Please note your account number - you need it to sign in.")
        self.app.show("login")


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
class DashboardFrame(tk.Frame):
    MENU = [
        ("overview", "\U0001F4CA   Overview"),
        ("deposit", "\u2795   Deposit Money"),
        ("withdraw", "\u2796   Withdraw Money"),
        ("profile", "\U0001F464   My Profile"),
        ("close", "\U0001F5D1   Close Account"),
    ]

    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app = app
        self.nav_buttons = {}

        side = tk.Frame(self, bg=NAVY, width=250)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="\U0001F3E6", bg=NAVY, fg=GOLD,
                 font=(FONT, 28)).pack(pady=(28, 0))
        tk.Label(side, text=BANK_NAME, bg=NAVY, fg=WHITE,
                 font=(FONT, 13, "bold")).pack(pady=(2, 26))

        for key, label in self.MENU:
            b = tk.Label(side, text=label, bg=NAVY, fg="#C7D2E5", anchor="w",
                         font=(FONT, 11), padx=26, pady=13, cursor="hand2")
            b.pack(fill="x")
            b.bind("<Button-1>", lambda e, k=key: self.show_page(k))
            b.bind("<Enter>", lambda e, w=b, k=key: self._hover(w, k, True))
            b.bind("<Leave>", lambda e, w=b, k=key: self._hover(w, k, False))
            self.nav_buttons[key] = b

        out = tk.Label(side, text="\u21AA   Sign Out", bg=NAVY, fg="#FCA5A5",
                       anchor="w", font=(FONT, 11, "bold"), padx=26, pady=14,
                       cursor="hand2")
        out.pack(side="bottom", fill="x", pady=14)
        out.bind("<Button-1>", lambda e: self.logout())

        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(main, bg=WHITE, height=70,
                          highlightthickness=1, highlightbackground=BORDER)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.title_lbl = tk.Label(header, text="", bg=WHITE, fg=NAVY,
                                  font=(FONT, 17, "bold"))
        self.title_lbl.pack(side="left", padx=30)
        self.user_lbl = tk.Label(header, text="", bg=WHITE, fg=MUTED,
                                 font=(FONT, 10))
        self.user_lbl.pack(side="right", padx=30)

        self.content = tk.Frame(main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=32, pady=26)

        self.active = "overview"

    # -- navigation --------------------------------------------------------
    def _hover(self, w, key, on):
        if key == self.active:
            return
        w.config(bg="#12315C" if on else NAVY)

    def start(self):
        u = self.app.current_user
        self.user_lbl.config(text=f"{u['name']}   |   A/C {u['accountNo.']}")
        self.show_page("overview")

    def logout(self):
        self.app.current_user = None
        self.app.show("login")

    def show_page(self, key):
        self.active = key
        for k, b in self.nav_buttons.items():
            b.config(bg=BLUE if k == key else NAVY,
                     fg=WHITE if k == key else "#C7D2E5")
        for w in self.content.winfo_children():
            w.destroy()
        titles = {"overview": "Account Overview", "deposit": "Deposit Money",
                  "withdraw": "Withdraw Money", "profile": "My Profile",
                  "close": "Close Account"}
        self.title_lbl.config(text=titles[key])
        getattr(self, f"page_{key}")()

    # -- pages -------------------------------------------------------------
    def page_overview(self):
        u = self.app.current_user
        hero = tk.Frame(self.content, bg=NAVY)
        hero.pack(fill="x")
        tk.Label(hero, text="AVAILABLE BALANCE", bg=NAVY, fg="#9FB0CC",
                 font=(FONT, 10, "bold")).pack(anchor="w", padx=30, pady=(24, 0))
        tk.Label(hero, text=money(u["balance"]), bg=NAVY, fg=WHITE,
                 font=(FONT, 34, "bold")).pack(anchor="w", padx=30)
        tk.Label(hero, text=f"Account No.  {u['accountNo.']}", bg=NAVY, fg=GOLD,
                 font=(FONT, 11, "bold")).pack(anchor="w", padx=30, pady=(4, 24))

        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x", pady=22)
        HoverButton(row, "\u2795  Deposit", lambda: self.show_page("deposit"),
                    bg=GREEN, hover=GREEN_HOVER).pack(side="left")
        HoverButton(row, "\u2796  Withdraw", lambda: self.show_page("withdraw")
                    ).pack(side="left", padx=12)

        info = card(self.content)
        info.pack(fill="x")
        tk.Label(info, text="Account Details", bg=WHITE, fg=NAVY,
                 font=(FONT, 13, "bold")).grid(row=0, column=0, sticky="w",
                                               padx=24, pady=(18, 8), columnspan=2)
        rows = [("Name", u["name"]), ("Age", u["age"]),
                ("Contact", u["contact"]), ("Email", u["email"]),
                ("Account No.", u["accountNo."]), ("Balance", money(u["balance"]))]
        for i, (k, v) in enumerate(rows, start=1):
            tk.Label(info, text=k, bg=WHITE, fg=MUTED, font=(FONT, 10),
                     width=16, anchor="w").grid(row=i, column=0, padx=(24, 0), pady=5, sticky="w")
            tk.Label(info, text=str(v), bg=WHITE, fg=TEXT,
                     font=(FONT, 11, "bold")).grid(row=i, column=1, pady=5, sticky="w")
        tk.Label(info, text="", bg=WHITE).grid(row=len(rows) + 1, column=0, pady=6)

    def _txn_page(self, heading, sub, button, color, hover, action):
        box = card(self.content)
        box.pack(anchor="nw")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(padx=40, pady=32)
        u = self.app.current_user
        tk.Label(inner, text=heading, bg=WHITE, fg=NAVY,
                 font=(FONT, 16, "bold")).pack(anchor="w")
        tk.Label(inner, text=sub, bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w", pady=(2, 4))
        tk.Label(inner, text=f"Current balance: {money(u['balance'])}", bg=WHITE,
                 fg=TEXT, font=(FONT, 11, "bold")).pack(anchor="w", pady=(0, 18))
        amt = Field(inner, "AMOUNT (\u20b9)", width=30)
        amt.pack(fill="x", pady=(0, 16))
        amt.entry.focus_set()
        pin = Field(inner, "CONFIRM WITH YOUR PIN", show="\u2022", width=30)
        pin.pack(fill="x", pady=(0, 22))
        HoverButton(inner, button, lambda: action(amt, pin), bg=color,
                    hover=hover).pack(anchor="w")

    def _parse_amount(self, amt, pin):
        u = self.app.current_user
        if pin.get() != str(u["pin"]):
            messagebox.showerror("Incorrect PIN", "The PIN you entered is wrong.")
            return None
        try:
            value = round(float(amt.get()), 2)
        except ValueError:
            messagebox.showwarning("Invalid amount", "Enter a valid number.")
            return None
        if value <= 0:
            messagebox.showwarning("Invalid amount", "Amount must be greater than zero.")
            return None
        return value

    def page_deposit(self):
        def do(amt, pin):
            value = self._parse_amount(amt, pin)
            if value is None:
                return
            if value > DEPOSIT_LIMIT:
                return messagebox.showerror(
                    "Limit exceeded",
                    f"Sorry, too big an amount. Max per deposit is {money(DEPOSIT_LIMIT)}.")
            u = self.app.current_user
            u["balance"] = round(u["balance"] + value, 2)
            Bank.save()
            messagebox.showinfo("Success", "Money deposited successfully.")
            self.show_page("overview")

        self._txn_page("Deposit funds",
                       f"Maximum {money(DEPOSIT_LIMIT)} per transaction.",
                       "Deposit", GREEN, GREEN_HOVER, do)

    def page_withdraw(self):
        def do(amt, pin):
            value = self._parse_amount(amt, pin)
            if value is None:
                return
            u = self.app.current_user
            if u["balance"] < value:
                return messagebox.showerror("Declined", "Insufficient funds.")
            u["balance"] = round(u["balance"] - value, 2)
            Bank.save()
            messagebox.showinfo("Success", "Money withdrawn successfully.")
            self.show_page("overview")

        self._txn_page("Withdraw funds", "Withdraw cash from your account.",
                       "Withdraw", BLUE, BLUE_HOVER, do)

    def page_profile(self):
        u = self.app.current_user
        box = card(self.content)
        box.pack(anchor="nw")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(padx=40, pady=30)
        tk.Label(inner, text="Update your details", bg=WHITE, fg=NAVY,
                 font=(FONT, 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        tk.Label(inner, text="Account number and balance cannot be changed. "
                             "Leave a field unchanged to keep it.",
                 bg=WHITE, fg=MUTED, font=(FONT, 10)).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(2, 18))

        name = Field(inner, "FULL NAME", value=u["name"], width=28)
        age = Field(inner, "AGE", value=str(u["age"]), width=28)
        contact = Field(inner, "CONTACT", value=str(u["contact"]), width=28)
        email = Field(inner, "EMAIL", value=u["email"], width=28)
        newpin = Field(inner, "NEW PIN (leave empty to keep)", show="\u2022", width=28)
        curpin = Field(inner, "CURRENT PIN (required)", show="\u2022", width=28)

        name.grid(row=2, column=0, padx=(0, 14), pady=7, sticky="ew")
        age.grid(row=2, column=1, pady=7, sticky="ew")
        contact.grid(row=3, column=0, padx=(0, 14), pady=7, sticky="ew")
        email.grid(row=3, column=1, pady=7, sticky="ew")
        newpin.grid(row=4, column=0, padx=(0, 14), pady=7, sticky="ew")
        curpin.grid(row=4, column=1, pady=7, sticky="ew")

        def save():
            if curpin.get() != str(u["pin"]):
                return messagebox.showerror("Incorrect PIN",
                                            "Current PIN is wrong.")
            if not name.get() or not email.get():
                return messagebox.showwarning("Missing", "Name and email are required.")
            if not age.get().isdigit() or int(age.get()) < 18:
                return messagebox.showwarning("Invalid age", "Age must be a number, 18 or above.")
            if not (contact.get().isdigit() and len(contact.get()) == 10):
                return messagebox.showwarning("Invalid contact", "Contact must be 10 digits.")
            if newpin.get() and not (newpin.get().isdigit() and len(newpin.get()) == 4):
                return messagebox.showwarning("Invalid PIN", "New PIN must be exactly 4 digits.")

            u["name"] = name.get()
            u["age"] = int(age.get())
            u["contact"] = int(contact.get())
            u["email"] = email.get()
            if newpin.get():
                u["pin"] = int(newpin.get())
            Bank.save()
            self.user_lbl.config(text=f"{u['name']}   |   A/C {u['accountNo.']}")
            messagebox.showinfo("Saved", "Details updated successfully.")
            self.show_page("overview")

        HoverButton(inner, "Save Changes", save).grid(
            row=5, column=0, sticky="w", pady=(18, 0))

    def page_close(self):
        box = card(self.content)
        box.pack(anchor="nw")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(padx=40, pady=32)
        tk.Label(inner, text="Close your account", bg=WHITE, fg=RED,
                 font=(FONT, 16, "bold")).pack(anchor="w")
        tk.Label(inner, text="This permanently deletes your account and all its data.\n"
                             "This action cannot be undone.",
                 bg=WHITE, fg=MUTED, font=(FONT, 10), justify="left").pack(
            anchor="w", pady=(4, 18))
        pin = Field(inner, "CONFIRM WITH YOUR PIN", show="\u2022", width=30)
        pin.pack(fill="x", pady=(0, 20))

        def delete():
            u = self.app.current_user
            if pin.get() != str(u["pin"]):
                return messagebox.showerror("Incorrect PIN", "The PIN you entered is wrong.")
            if not messagebox.askyesno(
                    "Confirm", "Do you really want to delete your account?"):
                return
            Bank.data.remove(u)
            Bank.save()
            messagebox.showinfo("Closed", "User deleted successfully.")
            self.logout()

        HoverButton(inner, "Delete My Account", delete, bg=RED,
                    hover=RED_HOVER).pack(anchor="w")


# --------------------------------------------------------------------------
# App shell
# --------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(BANK_NAME + " - Online Banking")
        self.geometry("1100x700")
        self.minsize(1000, 660)
        self.configure(bg=BG)
        self.current_user = None

        Bank.load()
        self.frames = {
            "login": LoginFrame(self),
            "register": RegisterFrame(self),
            "dashboard": DashboardFrame(self),
        }
        self.show("login")

    def show(self, name):
        for f in self.frames.values():
            f.pack_forget()
        frame = self.frames[name]
        frame.pack(fill="both", expand=True)
        if name in ("login", "register"):
            frame.reset()
        elif name == "dashboard":
            frame.start()


if __name__ == "__main__":
    App().mainloop()