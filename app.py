"""
Union Trust Bank - Streamlit web banking app
Uses the same data.json format as the original console program.

Install:  pip install streamlit
Run:      streamlit run bank_streamlit.py
"""
import json
import os
import random
import string

import streamlit as st

BANK_NAME = "Union Trust Bank"
DEPOSIT_LIMIT = 10000
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

st.set_page_config(page_title=f"{BANK_NAME} - Online Banking",
                   page_icon="🏦", layout="wide")

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
st.markdown("""
<style>
    #MainMenu, footer {visibility: hidden;}
    .block-container {padding-top: 2rem; max-width: 1100px;}

    [data-testid="stSidebar"] {background: #0B2545;}
    [data-testid="stSidebar"] * {color: #E5ECF8 !important;}
    [data-testid="stSidebar"] .stRadio label {padding: 6px 0;}

    .brand {font-size: 1.6rem; font-weight: 800; color: #0B2545; letter-spacing: .5px;}
    .brand span {color: #C9A227;}
    .tagline {color: #6B7280; margin-top: -6px; margin-bottom: 18px;}

    .hero {background: linear-gradient(135deg, #0B2545 0%, #1D4ED8 100%);
           border-radius: 16px; padding: 28px 34px; color: white; margin-bottom: 22px;}
    .hero .label {font-size: .8rem; letter-spacing: 1.5px; color: #B8C4D9; font-weight: 700;}
    .hero .amount {font-size: 2.8rem; font-weight: 800; margin: 2px 0 6px 0;}
    .hero .acc {color: #E6C75A; font-weight: 700; letter-spacing: 1px;}

    .detail-card {background: white; border: 1px solid #D1D5DB; border-radius: 12px;
                  padding: 8px 24px; margin-top: 8px;}
    .detail-row {display: flex; padding: 12px 0; border-bottom: 1px solid #EEF1F6;}
    .detail-row:last-child {border-bottom: none;}
    .detail-row .k {width: 180px; color: #6B7280; font-size: .9rem;}
    .detail-row .v {color: #1F2937; font-weight: 600;}

    div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: #1D4ED8; color: white; border: none; border-radius: 8px;
        padding: .55rem 1.4rem; font-weight: 600;}
    div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        background: #1E40AF; color: white;}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data layer (same rules as the original console code)
# --------------------------------------------------------------------------
def load_data():
    try:
        with open(DB_FILE, "r") as fs:
            return json.loads(fs.read())
    except FileNotFoundError:
        return []
    except Exception as err:
        st.warning(f"Could not read data.json: {err}")
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        fs.write(json.dumps(data, indent=2))


def generate_account_no(existing):
    while True:
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        acc = "".join(acc)
        if acc not in existing:
            return acc


def find_user(data, account_no, pin):
    try:
        pin = int(pin)
    except (TypeError, ValueError):
        return None
    for u in data:
        if u["accountNo."] == account_no and u["pin"] == pin:
            return u
    return None


def money(v):
    return f"₹ {v:,.2f}"


def parse_amount(text):
    try:
        v = round(float(text), 2)
    except ValueError:
        return None, "Enter a valid number."
    if v <= 0:
        return None, "Amount must be greater than zero."
    return v, None


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
if "data" not in st.session_state:
    st.session_state.data = load_data()
if "acc" not in st.session_state:      # account number of the signed-in user
    st.session_state.acc = None
if "flash" not in st.session_state:    # one-time success message
    st.session_state.flash = None


def current_user():
    for u in st.session_state.data:
        if u["accountNo."] == st.session_state.acc:
            return u
    return None


def flash(msg):
    st.session_state.flash = msg


def show_flash():
    if st.session_state.flash:
        st.success(st.session_state.flash)
        st.session_state.flash = None


def brand_header():
    st.markdown(f'<div class="brand">🏦 UNION <span>TRUST</span> BANK</div>'
                f'<div class="tagline">Secure. Simple. Trusted.</div>',
                unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Signed-out pages
# --------------------------------------------------------------------------
def page_auth():
    brand_header()
    show_flash()
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        tab_login, tab_register = st.tabs(["Sign In", "Open an Account"])

        with tab_login:
            st.subheader("Welcome back")
            with st.form("login_form"):
                acc = st.text_input("Account number")
                pin = st.text_input("4-digit PIN", type="password", max_chars=4)
                go = st.form_submit_button("Sign In", use_container_width=True)
            if go:
                user = find_user(st.session_state.data, acc.strip(), pin.strip())
                if user:
                    st.session_state.acc = user["accountNo."]
                    st.rerun()
                else:
                    st.error("Invalid account number or PIN.")

        with tab_register:
            st.subheader("Open a new account")
            st.caption("You must be 18 or older. PIN must be exactly 4 digits.")
            with st.form("register_form", clear_on_submit=False):
                c1, c2 = st.columns(2)
                name = c1.text_input("Full name")
                age = c2.number_input("Age", min_value=0, max_value=120, value=18, step=1)
                contact = c1.text_input("Contact number (10 digits)", max_chars=10)
                email = c2.text_input("Email ID")
                pin = c1.text_input("Create 4-digit PIN", type="password", max_chars=4)
                pin2 = c2.text_input("Confirm PIN", type="password", max_chars=4)
                create = st.form_submit_button("Create Account", use_container_width=True)

            if create:
                name, contact, email = name.strip(), contact.strip(), email.strip()
                if not all([name, contact, email, pin, pin2]):
                    st.warning("Please fill in all fields.")
                elif age < 18:
                    st.error("Bank account cannot be created (under 18).")
                elif not (contact.isdigit() and len(contact) == 10):
                    st.warning("Contact must be a 10-digit number.")
                elif "@" not in email or "." not in email.split("@")[-1]:
                    st.warning("Enter a valid email address.")
                elif not (pin.isdigit() and len(pin) == 4):
                    st.error("PIN must be exactly 4 digits.")
                elif pin != pin2:
                    st.error("The two PINs do not match.")
                else:
                    existing = {u["accountNo."] for u in st.session_state.data}
                    info = {
                        "name": name,
                        "age": int(age),
                        "contact": int(contact),
                        "email": email,
                        "pin": int(pin),
                        "accountNo.": generate_account_no(existing),
                        "balance": 0,
                    }
                    st.session_state.data.append(info)
                    save_data(st.session_state.data)
                    st.success("Bank account created successfully!")
                    st.info(f"**Your account number:** `{info['accountNo.']}`  \n"
                            "Please note it down - you need it to sign in.")


# --------------------------------------------------------------------------
# Signed-in pages
# --------------------------------------------------------------------------
def page_overview(u):
    st.markdown(f"""
    <div class="hero">
        <div class="label">AVAILABLE BALANCE</div>
        <div class="amount">{money(u['balance'])}</div>
        <div class="acc">Account No.  {u['accountNo.']}</div>
    </div>""", unsafe_allow_html=True)

    st.subheader("Account details")
    rows = [("Name", u["name"]), ("Age", u["age"]), ("Contact", u["contact"]),
            ("Email", u["email"]), ("Account No.", u["accountNo."]),
            ("Balance", money(u["balance"]))]
    html = "".join(f'<div class="detail-row"><div class="k">{k}</div>'
                   f'<div class="v">{v}</div></div>' for k, v in rows)
    st.markdown(f'<div class="detail-card">{html}</div>', unsafe_allow_html=True)


def page_deposit(u):
    st.subheader("Deposit funds")
    st.caption(f"Maximum {money(DEPOSIT_LIMIT)} per transaction.")
    st.metric("Current balance", money(u["balance"]))
    with st.form("deposit_form", clear_on_submit=True):
        amt = st.text_input("Amount (₹)")
        pin = st.text_input("Confirm with your PIN", type="password", max_chars=4)
        go = st.form_submit_button("Deposit")
    if go:
        if pin != str(u["pin"]):
            st.error("The PIN you entered is wrong.")
            return
        value, err = parse_amount(amt)
        if err:
            st.warning(err)
        elif value > DEPOSIT_LIMIT:
            st.error(f"Sorry, too big an amount. Max per deposit is {money(DEPOSIT_LIMIT)}.")
        else:
            u["balance"] = round(u["balance"] + value, 2)
            save_data(st.session_state.data)
            flash("Money deposited successfully.")
            st.rerun()


def page_withdraw(u):
    st.subheader("Withdraw funds")
    st.caption("Withdraw cash from your account.")
    st.metric("Current balance", money(u["balance"]))
    with st.form("withdraw_form", clear_on_submit=True):
        amt = st.text_input("Amount (₹)")
        pin = st.text_input("Confirm with your PIN", type="password", max_chars=4)
        go = st.form_submit_button("Withdraw")
    if go:
        if pin != str(u["pin"]):
            st.error("The PIN you entered is wrong.")
            return
        value, err = parse_amount(amt)
        if err:
            st.warning(err)
        elif u["balance"] < value:
            st.error("Insufficient funds.")
        else:
            u["balance"] = round(u["balance"] - value, 2)
            save_data(st.session_state.data)
            flash("Money withdrawn successfully.")
            st.rerun()


def page_profile(u):
    st.subheader("Update your details")
    st.caption("Account number and balance cannot be changed. "
               "Leave the new PIN empty to keep your current one.")
    with st.form("profile_form"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name", value=u["name"])
        age = c2.number_input("Age", min_value=0, max_value=120, value=int(u["age"]))
        contact = c1.text_input("Contact", value=str(u["contact"]), max_chars=10)
        email = c2.text_input("Email", value=u["email"])
        newpin = c1.text_input("New PIN (optional)", type="password", max_chars=4)
        curpin = c2.text_input("Current PIN (required)", type="password", max_chars=4)
        go = st.form_submit_button("Save Changes")
    if go:
        if curpin != str(u["pin"]):
            st.error("Current PIN is wrong.")
        elif not name.strip() or not email.strip():
            st.warning("Name and email are required.")
        elif age < 18:
            st.warning("Age must be 18 or above.")
        elif not (contact.strip().isdigit() and len(contact.strip()) == 10):
            st.warning("Contact must be 10 digits.")
        elif newpin and not (newpin.isdigit() and len(newpin) == 4):
            st.warning("New PIN must be exactly 4 digits.")
        else:
            u["name"], u["age"] = name.strip(), int(age)
            u["contact"], u["email"] = int(contact.strip()), email.strip()
            if newpin:
                u["pin"] = int(newpin)
            save_data(st.session_state.data)
            flash("Details updated successfully.")
            st.rerun()


def page_close(u):
    st.subheader("Close your account")
    st.error("This permanently deletes your account and all its data. "
             "This action cannot be undone.")
    with st.form("close_form"):
        pin = st.text_input("Confirm with your PIN", type="password", max_chars=4)
        sure = st.checkbox("I really want to delete my account")
        go = st.form_submit_button("Delete My Account")
    if go:
        if pin != str(u["pin"]):
            st.error("The PIN you entered is wrong.")
        elif not sure:
            st.warning("Please tick the confirmation box.")
        else:
            st.session_state.data.remove(u)
            save_data(st.session_state.data)
            st.session_state.acc = None
            flash("User deleted successfully.")
            st.rerun()


def page_dashboard():
    u = current_user()
    if u is None:
        st.session_state.acc = None
        st.rerun()

    with st.sidebar:
        st.markdown("## 🏦 Union Trust")
        st.markdown(f"**{u['name']}**  \nA/C `{u['accountNo.']}`")
        st.divider()
        page = st.radio("Menu", ["📊 Overview", "➕ Deposit Money",
                                 "➖ Withdraw Money", "👤 My Profile",
                                 "🗑 Close Account"],
                        label_visibility="collapsed")
        st.divider()
        if st.button("↪ Sign Out", use_container_width=True):
            st.session_state.acc = None
            st.rerun()

    st.markdown(f'<div class="brand">{page.split(" ", 1)[1]}</div>',
                unsafe_allow_html=True)
    st.write("")
    show_flash()

    {"📊 Overview": page_overview,
     "➕ Deposit Money": page_deposit,
     "➖ Withdraw Money": page_withdraw,
     "👤 My Profile": page_profile,
     "🗑 Close Account": page_close}[page](u)


# --------------------------------------------------------------------------
# Router
# --------------------------------------------------------------------------
if st.session_state.acc is None:
    page_auth()
else:
    page_dashboard()