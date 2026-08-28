import streamlit as st
import psycopg2
import hashlib
import datetime
import pandas as pd

def get_connection():
    """Establishes a connection to PostgreSQL using Streamlit secrets."""
    try:
        db_url = st.secrets["DATABASE_URL"]
    except KeyError:
        raise KeyError("DATABASE_URL not found in .streamlit/secrets.toml. Please configure your secrets.")
    return psycopg2.connect(db_url)

def init_db():
    """Initializes PostgreSQL tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create Users Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    
    # Create Loan History Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS loan_history (
        id SERIAL PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        income_annum REAL,
        loan_amount REAL,
        loan_term INTEGER,
        cibil_score INTEGER,
        total_assets REAL,
        predicted_status TEXT,
        approval_probability REAL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    
    conn.commit()
    cursor.close()
    conn.close()

def _hash_password(password: str) -> str:
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def create_user(username, email, password, full_name):
    """Creates a new user. Returns user_id if successful, or raises ValueError."""
    conn = get_connection()
    cursor = conn.cursor()
    password_hash = _hash_password(password)
    
    try:
        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash, full_name) 
            VALUES (%s, %s, %s, %s) 
            RETURNING id;
            """,
            (username.strip(), email.strip().lower(), password_hash, full_name.strip())
        )
        user_id = cursor.fetchone()[0]
        conn.commit()
        return user_id
    except psycopg2.IntegrityError as e:
        conn.rollback()
        err_msg = str(e).lower()
        if "username" in err_msg:
            raise ValueError("Username already exists.")
        elif "email" in err_msg:
            raise ValueError("Email already exists.")
        else:
            raise ValueError("Database Integrity Error.")
    finally:
        cursor.close()
        conn.close()

def authenticate_user(username, password):
    """Authenticates a user. Returns a dict of user info if successful, None otherwise."""
    conn = get_connection()
    cursor = conn.cursor()
    password_hash = _hash_password(password)
    
    try:
        cursor.execute(
            "SELECT id, username, email, full_name FROM users WHERE username = %s AND password_hash = %s",
            (username.strip(), password_hash)
        )
        user = cursor.fetchone()
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'full_name': user[3]
            }
        return None
    finally:
        cursor.close()
        conn.close()

def get_user_profile(user_id):
    """Retrieves a user's profile information."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, username, email, full_name, created_at FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'full_name': user[3],
                'created_at': user[4]
            }
        return None
    finally:
        cursor.close()
        conn.close()

def update_user_profile(user_id, full_name=None, email=None, new_password=None):
    """Updates a user's profile."""
    conn = get_connection()
    cursor = conn.cursor()
    
    updates = []
    params = []
    
    if full_name:
        updates.append("full_name = %s")
        params.append(full_name.strip())
    if email:
        updates.append("email = %s")
        params.append(email.strip().lower())
    if new_password:
        updates.append("password_hash = %s")
        params.append(_hash_password(new_password))
        
    if not updates:
        cursor.close()
        conn.close()
        return True
        
    query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
    params.append(user_id)
    
    try:
        cursor.execute(query, tuple(params))
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        raise ValueError("Email might already be in use by another account.")
    finally:
        cursor.close()
        conn.close()

def save_loan_prediction(user_id, data_dict, status, probability):
    """Saves a loan prediction result to the history table."""
    conn = get_connection()
    cursor = conn.cursor()
    
    total_assets = (
        data_dict.get('residential_assets_value', 0) + 
        data_dict.get('commercial_assets_value', 0) + 
        data_dict.get('luxury_assets_value', 0) + 
        data_dict.get('bank_asset_value', 0)
    )
    
    try:
        cursor.execute('''
        INSERT INTO loan_history 
        (user_id, income_annum, loan_amount, loan_term, cibil_score, total_assets, predicted_status, approval_probability) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            user_id,
            data_dict.get('income_annum', 0),
            data_dict.get('loan_amount', 0),
            data_dict.get('loan_term', 0),
            data_dict.get('cibil_score', 0),
            total_assets,
            status,
            probability
        ))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def get_user_loan_history(user_id):
    """Retrieves all past predictions for a user as a pandas DataFrame."""
    conn = get_connection()
    try:
        query = "SELECT * FROM loan_history WHERE user_id = %s ORDER BY created_at DESC"
        df = pd.read_sql_query(query, conn, params=(user_id,))
        return df
    finally:
        conn.close()

# Auto-initialize tables on startup
try:
    init_db()
except Exception:
    pass