import streamlit as st
from src.database import get_connection

try:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
    tables = cur.fetchall()
    st.success("✅ Connection Successful! Found tables in Supabase:")
    for t in tables:
        st.write(f"- {t[0]}")
    conn.close()
except Exception as e:
    st.error(f"❌ Connection Failed: {e}")