"""
Premium Budget Manager - A modern, professional finance app
Features: Advanced analytics, beautiful charts, AI insights, budget tracking
"""

import sqlite3
from datetime import date, datetime, timedelta
from typing import Optional, Tuple, List, Dict, Any
import os
import socket
import json
from pathlib import Path
import io

import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Rectangle
import plotly.express as px
import plotly.graph_objects as go

# === ADDED: authentication & per-user DB imports ===
try:
    import streamlit_authenticator as stauth
    from streamlit_authenticator import Hasher
except Exception:
    stauth = None
    Hasher = None

import hashlib


# === SESSION & ACCESS CONTROL HELPERS ===
def require_login():
    """
    Decorator/check function to require user login.
    If user is not logged in, show login screen and stop execution.
    Call this at the START of any protected page function.
    """
    if "username" not in st.session_state or not st.session_state.get("username"):
        st.error("❌ Access Denied: Please log in first.")
        st.info("👈 Use the sidebar to login or create an account.")
        st.stop()


def init_session_state():
    """
    Initialize session state on app startup.
    Ensures 'username' key exists (may be None if not logged in).
    """
    if "username" not in st.session_state:
        st.session_state["username"] = None
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False


def is_logged_in() -> bool:
    """Check if user is currently logged in."""
    return "username" in st.session_state and bool(st.session_state.get("username"))


def login_user(username: str):
    """
    Log in a user by setting session state.
    Call this after successful authentication.
    """
    st.session_state["username"] = username
    st.session_state["logged_in"] = True


def logout_user():
    """
    Log out the current user and clear all session data.
    Call this when user clicks Logout button.
    """
    # Clear all session state variables
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.session_state["username"] = None
    st.session_state["logged_in"] = False


try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.naive_bayes import MultinomialNB
    HAS_ML = True
except ImportError:
    HAS_ML = False

import importlib
import importlib.util

spec = importlib.util.find_spec("st_aggrid")
if spec is not None:
    st_aggrid = importlib.import_module("st_aggrid")
    AgGrid = getattr(st_aggrid, "AgGrid", None)
    GridOptionsBuilder = getattr(st_aggrid, "GridOptionsBuilder", None)
    HAS_AGGRID = True
else:
    AgGrid = None
    GridOptionsBuilder = None
    HAS_AGGRID = False

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Premium Budget Manager",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM STYLING ====================
def apply_custom_styling():
    st.markdown("""
    <style>
    /* === MAIN APP BACKGROUND === */
    .stApp {
        background: linear-gradient(135deg, #0f0f1e 0%, #1a1a3e 50%, #0f2027 100%);
        color: #e0e0e0;
    }
    
    /* === TEXT COLORS === */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    
    p, span, label {
        color: #d0d0d0;
    }
    
    /* === SIDEBAR STYLING === */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        box-shadow: 4px 0 20px rgba(0,0,0,0.5);
        border-right: 2px solid #667eea;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #64b5f6;
        text-shadow: 0 2px 8px rgba(100, 181, 246, 0.3);
    }
    
    /* === NAVIGATION RADIO BUTTONS === */
    [data-testid="stSidebar"] .stRadio > label > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        border: 2px solid transparent;
        transition: all 0.3s ease;
    }
    
    [data-testid="stSidebar"] .stRadio > label > div:hover {
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.6);
        transform: translateY(-2px);
        border-color: #64b5f6;
    }
    
    [data-testid="stSidebar"] .stRadio > label > div[data-checked="true"] {
        background: linear-gradient(90deg, #764ba2 0%, #667eea 100%);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.8);
        border-color: #64b5f6;
    }
    
    /* === METRIC CARDS === */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        border: 1px solid rgba(100, 181, 246, 0.3);
    }
    
    /* === BUTTONS === */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 12px 24px;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
        transform: translateY(-2px);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* === INPUT FIELDS === */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select,
    .stDateInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: #2d3436 !important;
        color: #e0e0e0 !important;
        border: 2px solid #667eea !important;
        border-radius: 8px !important;
        padding: 10px 12px !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stDateInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #764ba2 !important;
        box-shadow: 0 0 10px rgba(118, 75, 162, 0.4) !important;
    }
    
    /* === DATAFRAMES === */
    .stDataFrame {
        background: #2d3436 !important;
        border-radius: 12px !important;
        overflow: hidden;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    }
    
    [data-testid="stDataFrame"] > div {
        background: #2d3436 !important;
    }
    
    /* === TABS === */
    .stTabs > [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }
    
    .stTabs > [data-baseweb="tab-list"] button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 8px;
        padding: 12px 20px;
        font-weight: 600;
        border: none;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .stTabs > [data-baseweb="tab-list"] button[aria-selected="true"] {
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* === EXPANDERS === */
    [data-testid="stExpander"] > div {
        background: linear-gradient(135deg, #2d3436 0%, #2d3d4e 100%);
        border: 2px solid #667eea;
        border-radius: 8px;
    }
    
    [data-testid="stExpander"] > button {
        color: #64b5f6;
        font-weight: 600;
    }
    
    /* === DIVIDERS === */
    hr {
        border-color: #667eea;
        opacity: 0.3;
    }
    
    /* === INFO/WARNING/ERROR MESSAGES === */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid;
    }
    
    /* === PLOTLY CHARTS === */
    .stPlotlyChart {
        background: transparent !important;
    }
    
    /* === METRIC VALUES === */
    [data-testid="metric-container"] > div > div > div {
        color: white;
    }
    
    /* === SCROLLBAR === */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1a1a2e;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #764ba2 0%, #667eea 100%);
    }
    
    </style>
    """, unsafe_allow_html=True)

apply_custom_styling()

# Compatibility helper: use st.color_input when available, otherwise fall back to st.color_picker
def color_input_compat(label: str, value: str = "#667eea", key: Optional[str] = None, **kwargs) -> str:
    """Use st.color_input if available, otherwise fall back to st.color_picker.

    This keeps the app working on Streamlit versions that don't expose
    `st.color_input` while preserving the newer API when available.
    """
    if hasattr(st, "color_input"):
        try:
            return st.color_input(label, value=value, key=key, **kwargs)
        except TypeError:
            # Some versions may have a slightly different signature
            return st.color_input(label, value=value)
    else:
        # Older Streamlit versions provide color_picker with a similar signature
        try:
            return st.color_picker(label, value, key=key)
        except TypeError:
            return st.color_picker(label, value)

# ==================== DATABASE SETUP ====================
DB_PATH = "budget.db"

def get_conn() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)

def execute(query: str, params: Tuple = ()) -> None:
    with get_conn() as conn:
        conn.execute(query, params)
        conn.commit()

def fetch_df(query: str, params: Tuple = ()) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)

# === ADDED: Per-user SQLite DB helpers ===
USER_DB_PATH = "user_data.db"

def get_user_conn() -> sqlite3.Connection:
    # allow multithreaded access for Streamlit
    return sqlite3.connect(USER_DB_PATH, check_same_thread=False)

def execute_user(query: str, params: Tuple = ()) -> None:
    with get_user_conn() as conn:
        conn.execute(query, params)
        conn.commit()

def fetch_user_df(query: str, params: Tuple = ()) -> pd.DataFrame:
    with get_user_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)

def init_user_db() -> None:
    # Create per-user transactions table if it doesn't exist
    with get_user_conn() as conn:
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                tx_type TEXT CHECK(tx_type IN ('income','expense')) NOT NULL,
                note TEXT,
                date TEXT NOT NULL
            )
        ''')
        # Also create a users table for authentication (simple local accounts)
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                display_name TEXT,
                password_hash TEXT NOT NULL,
                created_at TEXT
            )
        ''')
        conn.commit()

def add_user_transaction(username: str, tdate_iso: str, tx_type: str, amount: float, category: str = None, note: str = "") -> None:
    execute_user(
        "INSERT INTO transactions(username, amount, category, tx_type, note, date) VALUES(?, ?, ?, ?, ?, ?)",
        (username, float(amount), category, tx_type.lower(), note.strip(), tdate_iso)
    )

def get_user_transactions(username: str, start_iso: Optional[str] = None, end_iso: Optional[str] = None) -> pd.DataFrame:
    if start_iso and end_iso:
        query = """
            SELECT id, date AS date, tx_type AS type, category, amount, note
            FROM transactions
            WHERE username = ? AND DATE(date) >= DATE(?) AND DATE(date) <= DATE(?)
            ORDER BY DATE(date) DESC, id DESC
        """
        df = fetch_user_df(query, (username, start_iso, end_iso))
    else:
        query = """
            SELECT id, date AS date, tx_type AS type, category, amount, note
            FROM transactions
            WHERE username = ?
            ORDER BY DATE(date) DESC, id DESC
        """
        df = fetch_user_df(query, (username,))

    if not df.empty:
        # Format date for display (DD-MM-YYYY)
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%d-%m-%Y")
        df["type"] = df["type"].str.lower()
    return df

def update_user_transaction(txn_id: int, username: str, tdate_iso: str, tx_type: str, amount: float, category: str, note: str) -> None:
    execute_user(
        "UPDATE transactions SET date = ?, tx_type = ?, amount = ?, category = ?, note = ? WHERE id = ? AND username = ?",
        (tdate_iso, tx_type.lower(), float(amount), category, note.strip(), txn_id, username)
    )

def delete_user_transaction(txn_id: int, username: str) -> None:
    execute_user("DELETE FROM transactions WHERE id = ? AND username = ?", (txn_id, username))


# ==================== USER AUTH HELPERS (local DB) ====================
def hash_password(password: str) -> str:
    """Return a SHA-256 hex digest of the password. TODO: replace with bcrypt in production."""
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username: str, display_name: str, password: str) -> bool:
    """Create a new user in the user DB. Returns True on success, False if user exists."""
    now = datetime.utcnow().isoformat()
    pw_hash = hash_password(password)
    try:
        execute_user(
            "INSERT INTO users(username, display_name, password_hash, created_at) VALUES(?, ?, ?, ?)",
            (username.strip(), display_name.strip(), pw_hash, now)
        )
        return True
    except sqlite3.IntegrityError:
        return False


def get_user(username: str) -> Optional[Dict[str, Any]]:
    df = fetch_user_df("SELECT id, username, display_name, password_hash, created_at FROM users WHERE username = ?", (username,))
    if df.empty:
        return None
    row = df.iloc[0].to_dict()
    return row


def verify_user(username: str, password: str) -> bool:
    user = get_user(username)
    if not user:
        return False
    return hash_password(password) == user.get("password_hash")


def init_db() -> None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                emoji TEXT DEFAULT '',
                color TEXT DEFAULT '#667eea',
                budget_limit REAL DEFAULT 0
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tdate TEXT NOT NULL,
                ttype TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT,
                category_id INTEGER,
                created_at TEXT,
                FOREIGN KEY(category_id) REFERENCES categories(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                deadline TEXT,
                created_at TEXT
            )
        """)
        conn.commit()

def ensure_schema() -> None:
    init_db()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(categories)")
        cols = {r[1] for r in cur.fetchall()}
        
        if "color" not in cols:
            cur.execute("ALTER TABLE categories ADD COLUMN color TEXT DEFAULT '#667eea'")
        if "budget_limit" not in cols:
            cur.execute("ALTER TABLE categories ADD COLUMN budget_limit REAL DEFAULT 0")
        
        cur.execute("PRAGMA table_info(transactions)")
        trans_cols = {r[1] for r in cur.fetchall()}
        if "created_at" not in trans_cols:
            cur.execute("ALTER TABLE transactions ADD COLUMN created_at TEXT DEFAULT ''")
        
        conn.commit()

def seed_defaults() -> None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(1) FROM categories")
        if cur.fetchone()[0] == 0:
            defaults = [
                ("Income", "💸", "#10b981"),
                ("Food & Dining", "🍽️", "#f59e0b"),
                ("Transport", "🚌", "#3b82f6"),
                ("Shopping", "🛍️", "#ec4899"),
                ("Bills & Utilities", "🧾", "#8b5cf6"),
                ("Health & Fitness", "🩺", "#ef4444"),
                ("Entertainment", "🎬", "#f97316"),
                ("Savings", "🏦", "#06b6d4"),
                ("Other", "📦", "#6b7280"),
            ]
            cur.executemany(
                "INSERT INTO categories(name, emoji, color) VALUES(?, ?, ?)",
                defaults
            )
            conn.commit()

# ==================== UTILITY FUNCTIONS ====================
def iso(d: date | datetime | str) -> str:
    if isinstance(d, str):
        return d
    if isinstance(d, datetime):
        return d.date().isoformat()
    return d.isoformat()

def month_bounds(d: date) -> Tuple[str, str]:
    first = d.replace(day=1)
    if first.month == 12:
        nxt = first.replace(year=first.year + 1, month=1, day=1)
    else:
        nxt = first.replace(month=first.month + 1, day=1)
    last = nxt - timedelta(days=1)
    return first.isoformat(), min(d, last).isoformat()

def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def get_current_username() -> Optional[str]:
    return st.session_state.get("username") if "username" in st.session_state else None

# ==================== CATEGORY FUNCTIONS ====================
def get_categories_df() -> pd.DataFrame:
    return fetch_df("""
        SELECT id, name, emoji, color, budget_limit 
        FROM categories 
        ORDER BY name ASC
    """)

def add_category(name: str, emoji: str = "📦", color: str = "#667eea") -> None:
    execute(
        "INSERT OR IGNORE INTO categories(name, emoji, color) VALUES(?, ?, ?)",
        (name.strip(), emoji.strip(), color)
    )

def delete_category(cat_id: int) -> None:
    execute("DELETE FROM categories WHERE id = ?", (cat_id,))

def update_category_budget(cat_id: int, limit: float) -> None:
    execute("UPDATE categories SET budget_limit = ? WHERE id = ?", (limit, cat_id))

def update_category_emoji(cat_id: int, emoji: str) -> None:
    """Update the emoji for a category."""
    execute("UPDATE categories SET emoji = ? WHERE id = ?", (emoji.strip(), cat_id))

# ==================== TRANSACTION FUNCTIONS ====================
def get_transactions_df(start_iso: str, end_iso: str, category_id: Optional[int] = None) -> pd.DataFrame:
    if category_id:
        query = """
            SELECT t.id, t.tdate AS date, t.ttype AS type, 
                   COALESCE(c.name, '—') AS category, COALESCE(c.emoji, '') AS emoji,
                   COALESCE(c.color, '#667eea') AS color, t.amount, t.note, t.created_at
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE DATE(t.tdate) >= DATE(?)
                AND DATE(t.tdate) <= DATE(?)
                AND t.category_id = ?
            ORDER BY t.tdate DESC, t.id DESC
        """
        df = fetch_df(query, (start_iso, end_iso, category_id))
    else:
        query = """
            SELECT t.id, t.tdate AS date, t.ttype AS type, 
                   COALESCE(c.name, '—') AS category, COALESCE(c.emoji, '') AS emoji,
                   COALESCE(c.color, '#667eea') AS color, t.amount, t.note, t.created_at
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE DATE(t.tdate) >= DATE(?)
                AND DATE(t.tdate) <= DATE(?)
            ORDER BY t.tdate DESC, t.id DESC
        """
        df = fetch_df(query, (start_iso, end_iso))
    
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%d-%m-%Y")
        df["type"] = df["type"].str.lower()
    return df

def add_transaction(tdate_iso: str, ttype: str, amount: float, 
                   category_id: Optional[int], note: str) -> None:
    execute(
        """INSERT INTO transactions(tdate, ttype, amount, note, category_id) 
           VALUES(?, ?, ?, ?, ?)""",
        (tdate_iso, ttype.lower(), float(amount), note.strip(), category_id)
    )

def delete_transaction(txn_id: int) -> None:
    execute("DELETE FROM transactions WHERE id = ?", (txn_id,))

def get_transaction(txn_id: int) -> Optional[Dict[str, Any]]:
    """Return a single transaction as a dict or None if not found."""
    df = fetch_df("SELECT id, tdate, ttype, amount, note, category_id, created_at FROM transactions WHERE id = ?", (txn_id,))
    if df.empty:
        return None
    row = df.iloc[0].to_dict()
    return row

def update_transaction(txn_id: int, tdate_iso: str, ttype: str, amount: float, category_id: Optional[int], note: str) -> None:
    """Update an existing transaction row."""
    execute(
        """UPDATE transactions
           SET tdate = ?, ttype = ?, amount = ?, note = ?, category_id = ?
           WHERE id = ?""",
        (tdate_iso, ttype.lower(), float(amount), note.strip(), category_id, txn_id)
    )

# ==================== TRANSACTION UI HELPERS ====================

def render_edit_transaction_form(txn_id: int) -> None:
    """Render an edit form for a transaction (prefilled). Updates DB on save.

    The form allows editing date, type, category, amount, note and optionally the
    category emoji (which updates the category's emoji if provided).
    """
    username = get_current_username()

    # Prefer per-user transaction if user is authenticated
    if username:
        txn_df = fetch_user_df("SELECT id, date as tdate, tx_type as ttype, amount, note, category FROM transactions WHERE id = ? AND username = ?", (txn_id, username))
        if txn_df.empty:
            st.warning("Transaction not found.")
            return
        row = txn_df.iloc[0]
        txn = {
            'tdate': row['tdate'],
            'ttype': row['ttype'],
            'amount': row['amount'],
            'note': row['note'],
            'category': row['category']
        }
    else:
        txn = get_transaction(txn_id)
        if txn is None:
            st.warning("Transaction not found.")
            return

    st.subheader("Edit Transaction")
    cats = get_categories_df()
    cat_map = {f"{r['emoji']} {r['name']}": r['id'] for _, r in cats.iterrows()}
    cat_options = ["None"] + list(cat_map.keys())

    try:
        default_date = datetime.strptime(txn['tdate'], "%Y-%m-%d").date()
    except Exception:
        default_date = date.today()

    # Resolve default type capitalization
    default_type = txn.get('ttype') if txn.get('ttype') else txn.get('type') if txn.get('type') else 'expense'
    default_type = default_type.capitalize()

    # Resolve default category string
    default_cat = "None"
    if txn.get('category_id') is not None and not pd.isna(txn.get('category_id')):
        match = cats[cats['id'] == int(txn['category_id'])]
        if not match.empty:
            default_cat = f"{match.iloc[0]['emoji']} {match.iloc[0]['name']}"

    # Pre-fill emoji with category emoji (user can change it)
    pre_emoji = ""
    if default_cat != "None":
        pre_emoji = default_cat.split(" ", 1)[0]

    with st.form(f"edit_txn_{txn_id}"):
        e_date = st.date_input("Date", value=default_date)
        e_type = st.selectbox("Type", ["Expense", "Income"], index=0 if default_type.lower() == 'expense' else 1)
        e_amount = st.number_input("Amount (₹)", value=float(txn.get('amount', 0.0)), min_value=0.0, step=1.0)
        chosen = st.selectbox("Category", cat_options, index=cat_options.index(default_cat) if default_cat in cat_options else 0)
        e_emoji = st.text_input("Emoji (optional)", value=pre_emoji)
        e_note = st.text_area("Note (optional)", value=txn.get('note', ""))

        save = st.form_submit_button("Save Changes")
        cancel = st.form_submit_button("Cancel")

        if save:
            # If user-authenticated, update the per-user transaction row
            if username:
                category_name = None
                if chosen != "None":
                    # chosen is like '🍽️ Food & Dining' -> extract after first space
                    category_name = chosen.split(' ', 1)[1] if ' ' in chosen else chosen
                update_user_transaction(int(txn_id), username, iso(e_date), e_type.lower(), float(e_amount), category_name, e_note)
            else:
                category_id = cat_map.get(chosen) if chosen != "None" else None
                # Update transaction in global DB
                update_transaction(int(txn_id), iso(e_date), e_type.lower(), float(e_amount), category_id, e_note)
                # If emoji provided and category selected, update the category emoji
                if e_emoji and category_id:
                    update_category_emoji(category_id, e_emoji)

            st.success("Transaction updated.")
            # Clear edit state and rerun
            if 'edit_txn_id' in st.session_state:
                del st.session_state['edit_txn_id']
            st.rerun()

        if cancel:
            if 'edit_txn_id' in st.session_state:
                del st.session_state['edit_txn_id']
            st.rerun()


def render_delete_transaction_form(txn_id: int) -> None:
    """Render a small delete confirmation form for a transaction."""
    with st.form(f"del_txn_{txn_id}"):
        if st.form_submit_button("Delete"):
            username = get_current_username()
            if username:
                delete_user_transaction(int(txn_id), username)
            else:
                delete_transaction(int(txn_id))
            st.success("Transaction deleted.")
            # Ensure edit state cleared if it referenced this txn
            if st.session_state.get('edit_txn_id') == txn_id:
                del st.session_state['edit_txn_id']
            st.rerun()


# ==================== ANALYTICS FUNCTIONS ====================
def monthly_summary(d: date, username: Optional[str] = None) -> Tuple[float, float, float]:
    start, end = month_bounds(d)
    if username:
        df = get_user_transactions(username, start, end)
    else:
        df = get_transactions_df(start, end)
    if df.empty:
        return 0.0, 0.0, 0.0
    income = df[df["type"] == "income"]["amount"].sum()
    expense = df[df["type"] == "expense"]["amount"].sum()
    balance = income - expense
    return float(income), float(expense), float(balance)

def get_category_summary(start_iso: str, end_iso: str, ttype: str = "expense", username: Optional[str] = None) -> pd.DataFrame:
    # If username provided, compute category summary from per-user transactions
    if username:
        df = get_user_transactions(username, start_iso, end_iso)
        if df.empty:
            return pd.DataFrame(columns=["name", "emoji", "color", "budget_limit", "total"])
        grp = df[df["type"] == ttype].groupby("category")["amount"].sum().reset_index()
        grp = grp.rename(columns={"category": "name", "amount": "total"})
        # Attach placeholder columns for emoji/color/budget_limit to keep compatibility
        grp["emoji"] = ""
        grp["color"] = "#667eea"
        grp["budget_limit"] = 0
        grp = grp[["name", "emoji", "color", "budget_limit", "total"]]
        return grp.sort_values("total", ascending=False)

    query = """
        SELECT c.name, c.emoji, c.color, c.budget_limit,
               COALESCE(SUM(t.amount), 0) as total
        FROM categories c
        LEFT JOIN transactions t ON c.id = t.category_id
            AND t.ttype = ?
            AND DATE(t.tdate) >= DATE(?)
            AND DATE(t.tdate) <= DATE(?)
        WHERE c.id != (SELECT id FROM categories WHERE name = 'Income' LIMIT 1)
        GROUP BY c.id, c.name, c.emoji, c.color, c.budget_limit
        ORDER BY total DESC
    """
    return fetch_df(query, (ttype, start_iso, end_iso))

def get_daily_summary(start_iso: str, end_iso: str, username: Optional[str] = None) -> pd.DataFrame:
    # If username provided, compute daily summary from per-user transactions
    if username:
        df = get_user_transactions(username, start_iso, end_iso)
        if df.empty:
            return pd.DataFrame(columns=["date", "income", "expense"])
        df["date"] = pd.to_datetime(df["date"], dayfirst=True).dt.date
        inc = df[df["type"] == "income"].groupby("date")["amount"].sum().reset_index().rename(columns={"amount": "income"})
        exp = df[df["type"] == "expense"].groupby("date")["amount"].sum().reset_index().rename(columns={"amount": "expense"})
        res = pd.merge(inc, exp, on="date", how="outer").fillna(0)
        res = res.sort_values("date")
        res["date"] = pd.to_datetime(res["date"]).dt.date
        return res

    query = """
        SELECT DATE(tdate) as date,
               SUM(CASE WHEN ttype = 'income' THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN ttype = 'expense' THEN amount ELSE 0 END) as expense
        FROM transactions
        WHERE DATE(tdate) >= DATE(?) AND DATE(tdate) <= DATE(?)
        GROUP BY DATE(tdate)
        ORDER BY date ASC
    """
    return fetch_df(query, (start_iso, end_iso))

# ==================== CHART FUNCTIONS ====================
def create_donut_chart(df: pd.DataFrame, title: str) -> go.Figure:
    """Create an interactive donut chart"""
    df = df[df["total"] > 0]  # Only show categories with transactions
    if df.empty:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=df["emoji"].fillna("") + " " + df["name"],
        values=df["total"],
        hole=0.4,
        marker=dict(colors=df["color"]),
        textposition="inside",
        textinfo="label+percent"
    )])
    
    fig.update_layout(
        title=title,
        height=400,
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11)
    )
    return fig

def create_line_chart(df: pd.DataFrame, title: str) -> go.Figure:
    """Create an interactive line chart for daily summary"""
    if df.empty:
        return None
    
    df["date"] = pd.to_datetime(df["date"])
    df["net"] = df["income"] - df["expense"]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["income"],
        name="Income",
        fill="tozeroy",
        line=dict(color="#10b981", width=2)
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["expense"],
        name="Expense",
        fill="tozeroy",
        line=dict(color="#ef4444", width=2)
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["net"],
        name="Net",
        line=dict(color="#3b82f6", width=3, dash="dash")
    ))
    
    fig.update_layout(
        title=title,
        height=400,
        hovermode="x unified",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.2)'),
        yaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.2)')
    )
    return fig

def create_bar_chart(df: pd.DataFrame, title: str) -> go.Figure:
    """Create an interactive bar chart"""
    df = df[df["total"] > 0]
    if df.empty:
        return None
    
    fig = go.Figure(data=[go.Bar(
        x=df["emoji"].fillna("") + " " + df["name"],
        y=df["total"],
        marker=dict(color=df["color"]),
        text=df["total"].apply(lambda x: f"₹{x:,.0f}"),
        textposition="outside"
    )])
    
    fig.update_layout(
        title=title,
        height=400,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.2)')
    )
    return fig

# ==================== PAGE: DASHBOARD ====================
def page_dashboard(filters: Dict):
    # === PROTECTED PAGE: Require login ===
    require_login()
    
    st.header("💎 Dashboard")
    
    # Top metrics
    today = date.today()
    username = get_current_username()
    income, expense, balance = monthly_summary(today, username)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💸 Income", f"₹{income:,.0f}", 
                 delta="+12%" if income > 0 else None)
    with col2:
        st.metric("💸 Expense", f"₹{expense:,.0f}",
                 delta="-8%" if expense > 0 else None)
    with col3:
        st.metric("💰 Balance", f"₹{balance:,.0f}",
                 delta=f"₹{balance:,.0f}" if balance > 0 else None)
    with col4:
        save_rate = (balance / income * 100) if income > 0 else 0
        st.metric("📈 Save Rate", f"{save_rate:.1f}%",
                 delta="+3%" if save_rate > 0 else None)
    
    st.divider()
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        # Expense breakdown
        cat_summary = get_category_summary(iso(filters["start"]), iso(filters["end"]), "expense", username)
        if not cat_summary.empty:
            fig = create_donut_chart(cat_summary, "Expense Breakdown")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Daily trend
        daily = get_daily_summary(iso(filters["start"]), iso(filters["end"]), username)
        if not daily.empty:
            fig = create_line_chart(daily, "Daily Cash Flow")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
    
    # End of charts section (Recent Transactions removed per UI update)

# ==================== PAGE: ADD TRANSACTION ====================
def page_add_transaction():
    # === PROTECTED PAGE: Require login ===
    require_login()
    
    st.header("➕ Add Transaction")

    # Use a Streamlit form so inputs are submitted together
    with st.form("add_transaction_form"):
        col1, col2 = st.columns(2)

        with col1:
            tdate = st.date_input("Date", value=date.today())
            ttype = st.selectbox("Type", ["Expense", "Income"], index=0)
            amount = st.number_input("Amount (₹)", min_value=0.0, step=100.0, value=0.0)

        with col2:
            cats = get_categories_df()
            # Map display string -> category name for per-user storage
            cat_map = {f"{r['emoji']} {r['name']}": r['name'] for _, r in cats.iterrows()}
            cat_options = ["None"] + list(cat_map.keys())
            chosen = st.selectbox("Category", cat_options, index=0)

        note = st.text_area("Note (optional)", placeholder="Add description for this transaction...")

        # Place submit and clear buttons in the form; use column-level submit buttons for layout
        bcol1, bcol2, bcol3 = st.columns([1,1,1])
        submitted = bcol1.form_submit_button("✅ Save Transaction")
        cleared = bcol2.form_submit_button("🔄 Clear")

        if submitted:
            if amount <= 0:
                st.error("Amount must be greater than 0")
            else:
                username = get_current_username()
                if chosen != "None":
                    category_name = cat_map.get(chosen)
                else:
                    category_name = None

                if username:
                    add_user_transaction(username, iso(tdate), ttype.lower(), amount, category_name, note)
                else:
                    # fallback to global DB using category id lookup
                    # find id by category name if present
                    chosen_id = None
                    for _, r in cats.iterrows():
                        display = f"{r['emoji']} {r['name']}"
                        if display == chosen:
                            chosen_id = r['id']
                            break
                    add_transaction(iso(tdate), ttype.lower(), amount, chosen_id, note)

                st.success(f"✅ {ttype} of ₹{amount:,.0f} added successfully!")
                st.rerun()

        if cleared:
            # Rerun clears form values by reloading the page
            st.rerun()

# ==================== PAGE: ANALYTICS ====================
def page_analytics(filters: Dict):
    # === PROTECTED PAGE: Require login ===
    require_login()
    
    st.header("📊 Analytics")
    username = get_current_username()
    
    # Expense vs Income comparison
    col1, col2 = st.columns(2)
    
    with col1:
        expense_cat = get_category_summary(iso(filters["start"]), iso(filters["end"]), "expense", username)
        fig = create_bar_chart(expense_cat, "Expense by Category")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        income_cat = get_category_summary(iso(filters["start"]), iso(filters["end"]), "income", username)
        fig = create_bar_chart(income_cat, "Income by Category")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Monthly comparison
    st.subheader("Monthly Trend")
    daily = get_daily_summary(iso(filters["start"]), iso(filters["end"]), username)
    fig = create_line_chart(daily, "Income vs Expense Over Time")
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    
    # Statistics
    st.subheader("📈 Statistics")
    # Use per-user transactions if authenticated
    if username:
        df = get_user_transactions(username, iso(filters["start"]), iso(filters["end"]))
    else:
        df = get_transactions_df(iso(filters["start"]), iso(filters["end"]))
    
    if not df.empty:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_trans = len(df)
            st.metric("Total Transactions", total_trans)
        
        with col2:
            avg_expense = df[df["type"] == "expense"]["amount"].mean()
            st.metric("Avg Expense", f"₹{avg_expense:,.0f}")
        
        with col3:
            max_expense = df[df["type"] == "expense"]["amount"].max()
            st.metric("Max Expense", f"₹{max_expense:,.0f}")

# ==================== PAGE: HISTORY ====================
def page_history(filters: Dict):
    # === PROTECTED PAGE: Require login ===
    require_login()
    
    st.header("📚 Transaction History")
    
    username = get_current_username()
    if username:
        df = get_user_transactions(username, iso(filters["start"]), iso(filters["end"]))
    else:
        df = get_transactions_df(iso(filters["start"]), iso(filters["end"]))
    
    if filters.get("category") and filters["category"] != "All":
        df = df[df["category"] == filters["category"]]
    
    if filters.get("search"):
        df = df[
            df["note"].str.contains(filters["search"], case=False, na=False) |
            df["category"].str.contains(filters["search"], case=False, na=False)
        ]
    
    if df.empty:
        st.info("No transactions found.")
        return
    
    # Check if user is editing a transaction
    edit_id = st.session_state.get("edit_txn_id")
    if edit_id:
        render_edit_transaction_form(int(edit_id))
        st.divider()

    # Display options: choose between Table (desktop-friendly) and Cards (mobile-friendly)
    view_mode = st.radio("Display", ["Cards (mobile)", "Table (desktop)"], index=0, horizontal=True)

    def render_history_cards(df: pd.DataFrame) -> None:
        """Render transactions as compact card-style items in a 2-column grid.

        This layout stacks naturally on small screens (Streamlit will stack columns)
        and avoids wide tables that overflow on mobile.
        """
        cols = st.columns(2)
        i = 0
        for _, row in df.iterrows():
            col = cols[i % 2]
            with col:
                # Card-style container
                st.markdown(
                    f"""
                    <div style='background:#1f2937;padding:12px;border-radius:8px;margin-bottom:10px;'>
                        <div style='display:flex;justify-content:space-between;align-items:center;'>
                            <div style='font-weight:700;color:#fff'>{row['category']} {row.get('emoji','')}</div>
                            <div style='color:#9ca3af'>{row['date']}</div>
                        </div>
                        <div style='margin-top:8px;color:#d1d5db'>{row.get('note','') or '—'}</div>
                        <div style='display:flex;justify-content:space-between;align-items:center;margin-top:10px;'>
                            <div style='font-size:1.05em;font-weight:700;color:#fff'>₹{row.get('amount',0):,.2f}</div>
                            <div>
                                <button id='edit_{int(row['id'])}' style='margin-right:6px;padding:6px 10px;border-radius:6px;background:#4f46e5;color:white;border:none;'>✏️</button>
                                <button id='del_{int(row['id'])}' style='padding:6px 10px;border-radius:6px;background:#dc2626;color:white;border:none;'>🗑️</button>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Provide functional buttons below the HTML card for Streamlit interactivity
                row_col1, row_col2 = st.columns([1,1])
                with row_col1:
                    if st.button("Edit", key=f"card_edit_{int(row['id'])}"):
                        st.session_state['edit_txn_id'] = int(row['id'])
                        st.rerun()
                with row_col2:
                    with st.form(f"card_del_{int(row['id'])}"):
                        if st.form_submit_button("Delete"):
                            if username:
                                delete_user_transaction(int(row['id']), username)
                            else:
                                delete_transaction(int(row['id']))
                            st.success("Transaction deleted.")
                            if st.session_state.get('edit_txn_id') == int(row['id']):
                                del st.session_state['edit_txn_id']
                            st.rerun()

            i += 1

    if view_mode.startswith("Cards"):
        render_history_cards(df)
    else:
        # Table view (keeps inline actions) - suitable for wider screens
        st.subheader("📋 All Transactions (Table View)")
        # Table-like header
        hcol_date, hcol_type, hcol_cat, hcol_note, hcol_amt, hcol_actions = st.columns([1.2, 0.8, 1.5, 2.5, 1, 1.2])
        hcol_date.markdown("**Date**")
        hcol_type.markdown("**Type**")
        hcol_cat.markdown("**Category**")
        hcol_note.markdown("**Note**")
        hcol_amt.markdown("**Amount**")
        hcol_actions.markdown("**Actions**")

        st.divider()

        for _, row in df.iterrows():
            col_date, col_type, col_cat, col_note, col_amt, col_actions = st.columns([1.2, 0.8, 1.5, 2.5, 1, 1.2])
            col_date.write(str(row['date']))
            type_color = "#10b981" if row['type'] == "income" else "#ef4444"
            col_type.markdown(f"<span style='color: {type_color}; font-weight: bold;'>{row['type'].capitalize()}</span>", unsafe_allow_html=True)
            col_cat.write(f"{row.get('emoji','')} {row.get('category','')}")
            col_note.write(row.get('note','') or "—")
            col_amt.write(f"₹{row.get('amount',0):,.2f}")
            with col_actions:
                action_col1, action_col2 = st.columns(2)
                with action_col1:
                    if st.button("✏️", key=f"edit_{int(row['id'])}", help="Edit transaction"):
                        st.session_state['edit_txn_id'] = int(row['id'])
                        st.rerun()
                with action_col2:
                    with st.form(f"del_txn_{int(row['id'])}"):
                        if st.form_submit_button("🗑️", help="Delete transaction"):
                            if username:
                                delete_user_transaction(int(row['id']), username)
                            else:
                                delete_transaction(int(row['id']))
                            st.success("Transaction deleted.")
                            if st.session_state.get('edit_txn_id') == int(row['id']):
                                del st.session_state['edit_txn_id']
                            st.rerun()


# ==================== PAGE: SETTINGS ====================
def page_settings():
    # === PROTECTED PAGE: Require login ===
    require_login()
    
    st.header("⚙️ Settings")
    
    tabs = st.tabs(["Categories", "Budget Limits", "Export"])
    
    with tabs[0]:
        st.subheader("Manage Categories")
        
        # Add new category
        with st.form("add_cat"):
            col1, col2, col3 = st.columns(3)
            with col1:
                name = st.text_input("Category Name")
            with col2:
                emoji = st.text_input("Emoji", "📦")
            with col3:
                color = color_input_compat("Color", "#667eea")
            
            if st.form_submit_button("Add Category"):
                if name.strip():
                    add_category(name, emoji, color)
                    st.success(f"Category '{name}' added!")
                    st.rerun()
        
        # Existing categories
        st.subheader("Existing Categories")
        cats = get_categories_df()
        for _, cat in cats.iterrows():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"{cat['emoji']} {cat['name']}")
            with col2:
                # Edit action as a form submit (placeholder for future edit UI)
                with st.form(f"edit_cat_{cat['id']}"):
                    edit_sub = st.form_submit_button("Edit")
                    if edit_sub:
                        # Edit UI not implemented inline; placeholder to avoid accidental clicks
                        st.info("Edit action triggered. Use the Settings > Edit flow (not implemented).")
            with col3:
                # Delete action via a form submit to require explicit confirmation
                with st.form(f"del_cat_{cat['id']}"):
                    del_sub = st.form_submit_button("Delete")
                    if del_sub:
                        delete_category(cat['id'])
                        st.success("Category deleted!")
                        st.rerun()
    
    with tabs[1]:
        st.subheader("Set Budget Limits")
        cats = get_categories_df()
        for _, cat in cats.iterrows():
            col1, col2 = st.columns([2, 1])
            with col1:
                st.write(f"{cat['emoji']} {cat['name']}")
            with col2:
                limit = st.number_input(
                    "Monthly Limit (₹)",
                    value=float(cat['budget_limit']),
                    min_value=0.0,
                    step=1000.0,
                    key=f"budget_{cat['id']}"
                )
                if limit != float(cat['budget_limit']):
                    update_category_budget(cat['id'], limit)
                    st.success("Budget updated!")
    
    with tabs[2]:
        st.subheader("Export Data")
        username = get_current_username()
        if username:
            df = get_user_transactions(username, "2000-01-01", "2100-12-31")
        else:
            df = get_transactions_df("2000-01-01", "2100-12-31")
        
        if not df.empty:
            # CSV export
            csv = df.to_csv(index=False)
            st.download_button(
                "📥 Download CSV",
                csv,
                "transactions.csv",
                "text/csv"
            )
            
            # Excel export
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Transactions", index=False)
            st.download_button(
                "📊 Download Excel",
                buffer.getvalue(),
                "transactions.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

# ==================== SIDEBAR & NAVIGATION ====================
def main():
    # ========================================
    # 1. INITIALIZE SESSION STATE (at app startup)
    # ========================================
    init_session_state()
    
    # ========================================
    # 2. INITIALIZE DATABASES
    # ========================================
    ensure_schema()
    seed_defaults()
    init_user_db()

    # ========================================
    # 3. SETUP OPTIONAL AUTHENTICATOR
    # ========================================
    demo_credentials = None
    if Hasher is not None:
        try:
            demo_hashes = Hasher(["password123", "secret123"]).generate()
        except TypeError:
            demo_hashes = [hashlib.sha256(p.encode()).hexdigest() for p in ["password123", "secret123"]]

        demo_credentials = {
            "usernames": {
                "alice": {"name": "Alice", "password": demo_hashes[0]},
                "bob": {"name": "Bob", "password": demo_hashes[1]}
            }
        }

    cookie_name = st.secrets.get("cookie_name", {}).get("name") if isinstance(st.secrets, dict) else None
    cookie_key = st.secrets.get("cookie_key") if isinstance(st.secrets, dict) else None
    if not cookie_name:
        cookie_name = "premium_budget_cookie"
    if not cookie_key:
        cookie_key = "change-me-please"

    authenticator = None
    if stauth is not None and demo_credentials is not None:
        try:
            authenticator = stauth.Authenticate(
                demo_credentials,
                cookie_name=cookie_name,
                key=cookie_key,
                cookie_expiry_days=30,
            )
        except Exception:
            authenticator = None

    # ========================================
    # 4. CHECK LOGIN STATUS AND ROUTE
    # ========================================
    
    # If user is logged in, show dashboard UI
    if is_logged_in():
        # ====== LOGGED-IN STATE: Show sidebar navigation & pages ======
        with st.sidebar:
            # Account section with logout
            st.markdown(f"### 👤 Account: {st.session_state.get('username')}")
            if st.button("🚪 Logout", key="logout_btn"):
                logout_user()
                st.rerun()

            # Header with logo
            st.markdown("""
            <div style='text-align: center; padding: 20px 0;'>
                <h1 style='font-size: 2.5em; background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                            -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0;'>💎</h1>
                <h2 style='color: #64b5f6; margin: 10px 0 5px; font-size: 1.5em;'>Budget Manager</h2>
                <p style='color: #9db4c8; margin: 0; font-size: 0.9em;'>Premium Finance App</p>
            </div>
            """, unsafe_allow_html=True)

            st.divider()

            # Navigation menu with icons
            st.markdown("<h3 style='color: #64b5f6; text-align: center; margin-top: 20px;'>📱 Navigation</h3>", 
                       unsafe_allow_html=True)
            
            page = st.radio(
                "Go to",
                ["💎 Dashboard", "➕ Add Transaction", "📊 Analytics", "📚 History", "⚙️ Settings"],
                index=0,
                label_visibility="collapsed"
            )
            
            # Clean up the page name for routing
            page = page.split(" ", 1)[1] if " " in page else page
            
            st.divider()
            
            # Filters section
            st.markdown("<h3 style='color: #64b5f6;'>🎯 Filters</h3>", unsafe_allow_html=True)
            
            today = date.today()
            default_start, default_end = month_bounds(today)
            
            col1, col2 = st.columns(2)
            with col1:
                start = st.date_input(
                    "From",
                    value=datetime.strptime(default_start, "%Y-%m-%d").date(),
                    label_visibility="collapsed"
                )
            with col2:
                end = st.date_input(
                    "To",
                    value=datetime.strptime(default_end, "%Y-%m-%d").date(),
                    label_visibility="collapsed"
                )
            
            cats_df = get_categories_df()
            cat_options = ["All"] + [row["name"] for _, row in cats_df.iterrows()]
            category = st.selectbox("Category", cat_options, index=0, label_visibility="collapsed")
            
            search = st.text_input("🔍 Search", placeholder="Find transactions...")
            
            filters = {
                "start": start,
                "end": end,
                "category": category if category != "All" else None,
                "search": search
            }
            
            st.divider()
            
            # Network info section
            st.markdown("<h3 style='color: #64b5f6;'>🌐 Quick Info</h3>", unsafe_allow_html=True)
            
            with st.expander("📡 Network Access", expanded=False):
                local_ip = get_local_ip()
                port = int(os.environ.get("STREAMLIT_SERVER_PORT", 8501))
                
                st.markdown(f"""
                <div style='background: #2d3436; padding: 12px; border-radius: 8px; border-left: 4px solid #667eea;'>
                    <p style='margin: 8px 0; color: #9db4c8;'><strong>Local:</strong></p>
                    <code style='color: #64b5f6;'>http://localhost:{port}</code>
                    <p style='margin: 8px 0; color: #9db4c8; margin-top: 12px;'><strong>LAN:</strong></p>
                    <code style='color: #64b5f6;'>http://{local_ip}:{port}</code>
                </div>
                """, unsafe_allow_html=True)
            
            # Footer with version
            st.markdown("""
            <div style='text-align: center; padding: 20px 0 0; margin-top: 40px; border-top: 1px solid #667eea;'>
                <p style='color: #6b7280; font-size: 0.85em; margin: 10px 0;'>v2.0 Premium Edition</p>
                <p style='color: #6b7280; font-size: 0.8em; margin: 0;'>Made with ❤️ using Streamlit</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Page routing
        if page == "Dashboard":
            page_dashboard(filters)
        elif page == "Add Transaction":
            page_add_transaction()
        elif page == "Analytics":
            page_analytics(filters)
        elif page == "History":
            page_history(filters)
        elif page == "Settings":
            page_settings()
    
    else:
        # ====== NOT LOGGED-IN STATE: Show login/signup UI only ======
        st.sidebar.markdown("### 🔐 Account")
        auth_mode = st.sidebar.radio("Action", ["Login", "Sign Up"], index=0, key="auth_mode_radio")

        if auth_mode == "Login":
            st.sidebar.markdown("#### Local Login")
            input_user = st.sidebar.text_input("Username", key="local_login_user")
            input_pw = st.sidebar.text_input("Password", type="password", key="local_login_pw")
            if st.sidebar.button("🔓 Login", key="local_login_btn"):
                if not input_user or not input_pw:
                    st.sidebar.error("⚠️ Please enter both username and password.")
                elif verify_user(input_user, input_pw):
                    login_user(input_user)
                    st.sidebar.success(f"✅ Welcome, {input_user}!")
                    st.rerun()
                else:
                    st.sidebar.error("❌ Invalid username or password. Please try again.")

            if authenticator is not None:
                st.sidebar.markdown("---")
                if st.sidebar.button("Login with Streamlit-Authenticator", key="stauth_login_btn"):
                    import inspect
                    res = None
                    try:
                        sig = inspect.signature(authenticator.login)
                        params = [p for p in sig.parameters.keys() if p != 'self']
                        arg_map = { 'location': 'main', 'name': 'Login', 'label': 'Login' }
                        pos_args = [arg_map[p] for p in params if p in arg_map]
                        try:
                            res = authenticator.login(*pos_args)
                        except Exception:
                            try:
                                res = authenticator.login(location='main')
                            except Exception:
                                try:
                                    res = authenticator.login('main')
                                except Exception:
                                    res = None
                    except Exception:
                        try:
                            res = authenticator.login('Login', 'main')
                        except Exception:
                            res = None

                    if res:
                        try:
                            name, auth_status, st_username = res
                            if auth_status:
                                login_user(st_username)
                                st.rerun()
                            else:
                                st.sidebar.error('❌ Streamlit-Authenticator: login failed')
                        except Exception:
                            st.sidebar.error('❌ Streamlit-Authenticator: unexpected response')

        else:
            st.sidebar.markdown("#### Create New Account")
            new_user = st.sidebar.text_input("Choose a username", key="signup_user")
            new_name = st.sidebar.text_input("Display name (optional)", key="signup_name")
            new_pw = st.sidebar.text_input("Password", type="password", key="signup_pw")
            new_pw2 = st.sidebar.text_input("Confirm Password", type="password", key="signup_pw2")
            if st.sidebar.button("✍️ Create Account", key="signup_create_btn"):
                if not new_user or not new_pw:
                    st.sidebar.error("⚠️ Username and password are required")
                elif new_pw != new_pw2:
                    st.sidebar.error("⚠️ Passwords do not match")
                elif len(new_user) < 3:
                    st.sidebar.error("⚠️ Username must be at least 3 characters")
                elif len(new_pw) < 6:
                    st.sidebar.error("⚠️ Password must be at least 6 characters")
                else:
                    created = create_user(new_user, new_name or new_user, new_pw)
                    if created:
                        st.sidebar.success("✅ Account created successfully! You are now logged in.")
                        login_user(new_user)
                        st.rerun()
                    else:
                        st.sidebar.error("⚠️ Username already exists. Choose another.")

        # Welcome screen for unauthenticated users
        st.markdown("""
        <div style='text-align: center; padding: 40px 20px;'>
            <h1 style='color: #64b5f6; font-size: 2.5em; margin-bottom: 20px;'>💎 Premium Budget Manager</h1>
            <p style='color: #d0d0d0; font-size: 1.1em; margin-bottom: 40px;'>
                Manage your finances with advanced analytics and beautiful charts.
            </p>
            <div style='background: #1a1a2e; padding: 30px; border-radius: 12px; border: 2px solid #667eea; max-width: 600px; margin: 0 auto;'>
                <p style='color: #9db4c8; font-size: 1em;'>👈 Use the sidebar to login or create a new account to get started.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
