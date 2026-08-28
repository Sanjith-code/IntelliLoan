import streamlit as st
import os

# Mock the environment to allow loading secrets without running via `streamlit run`
from streamlit.web.bootstrap import load_config_options
import psycopg2

os.environ["STREAMLIT_SECRETS_FILE"] = "d:/Programs/Loan-approval/.streamlit/secrets.toml"
from src.database import get_connection

try:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='loan_history';")
    columns = cur.fetchall()
    print("loan_history columns:")
    for col in columns:
        print(f" - {col[0]}")
    conn.close()
except Exception as e:
    print("Error:", e)
