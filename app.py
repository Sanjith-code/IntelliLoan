import streamlit as st
import pandas as pd
import numpy as np
import os
import sys
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from supabase import create_client, Client

# 1. Connect to Supabase (Store these in .streamlit/secrets.toml in production)
SUPABASE_URL = st.secrets["supabase"]["url"]
SUPABASE_KEY = st.secrets["supabase"]["key"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Admin client (Requires service_role_key in secrets.toml) used to bypass email confirmations
try:
    SUPABASE_SERVICE_KEY = st.secrets["supabase"]["service_role_key"]
    supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
except KeyError:
    supabase_admin = None

# Restore Supabase auth session if it exists in Streamlit state
if 'access_token' in st.session_state and 'refresh_token' in st.session_state:
    try:
        supabase.auth.set_session(st.session_state['access_token'], st.session_state['refresh_token'])
    except Exception:
        pass

# 2. Initialize session state to track if the user is logged in
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

# 3. Build the Authentication Gate
if not st.session_state['authenticated']:
    st.markdown("""
    <style>
    .title-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important;
        border-radius: 12px !important; padding: 24px !important;
        text-align: center !important; margin-bottom: 24px !important;
    }
    .title-banner h1 { color: #ffffff !important; font-size: 2.1rem !important; font-weight: 700 !important; margin-bottom: 8px !important; }
    .title-banner p { color: #cbd5e1 !important; font-size: 1.05rem !important; margin: 0 !important; }
    .custom-card {
        background-color: #ffffff; padding: 24px; border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    </style>
    <div class="title-banner">
        <h1>IntelliLoan Analytics Engine</h1>
        <p>Automated Credit Underwriting & Risk Profiling Dashboard</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Secure Access Portal</h3>", unsafe_allow_html=True)
    
    login_tab, signup_tab = st.tabs(["Secure Login", "Register Account"])
    
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login to Dashboard", use_container_width=True)
            
            if submitted:
                try:
                    response = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    st.session_state['authenticated'] = True
                    st.session_state['user_id'] = response.user.id
                    st.session_state['access_token'] = response.session.access_token
                    st.session_state['refresh_token'] = response.session.refresh_token
                    
                    # Fetch user profile to get the full name
                    profile = supabase.table("user_profiles").select("*").eq("id", response.user.id).execute()
                    if profile.data:
                        st.session_state['current_user'] = profile.data[0]
                    else:
                        st.session_state['current_user'] = {"full_name": "User"}
                        
                    st.rerun()
                except Exception as e:
                    st.error("Invalid email or password.")
                    
    with signup_tab:
        with st.form("signup_form"):
            new_email = st.text_input("Email Address")
            new_name = st.text_input("Full Name")
            new_pass = st.text_input("Choose a Password", type="password")
            confirm_pass = st.text_input("Confirm Password", type="password")
            signup_submitted = st.form_submit_button("Create Account", use_container_width=True)
            
            if signup_submitted:
                if new_pass != confirm_pass:
                    st.error("Passwords do not match.")
                elif len(new_pass) < 6:
                    st.error("Password must be at least 6 characters.")
                elif not new_email or not new_name:
                    st.error("All fields are required.")
                else:
                    try:
                        if supabase_admin:
                            # Bypass email confirmation using Admin API
                            response = supabase_admin.auth.admin.create_user({
                                "email": new_email, 
                                "password": new_pass,
                                "user_metadata": {"full_name": new_name},
                                "email_confirm": True
                            })
                            st.success("Account created instantly! You can now log in using the Secure Login tab.")
                        else:
                            # Fallback: Register with standard auth
                            response = supabase.auth.sign_up({
                                "email": new_email, 
                                "password": new_pass,
                                "options": {
                                    "data": {
                                        "full_name": new_name
                                    }
                                }
                            })
                            st.success("Account created successfully! Please check your email to verify it, then log in using the Secure Login tab.")
                    except Exception as e:
                        st.error(f"An error occurred during registration: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop() # Halts the script so the dashboard below doesn't load

# 4. The Dashboard (Only visible if authenticated)
st.title("IntelliLoan Dashboard")
st.write(f"Secure session active for User ID: {st.session_state['user_id']}")
# ... paste all your existing dashboard code below this line ...

# Ensure src directory is in the import path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

try:
    import predict
    import importlib
    importlib.reload(predict)
    from predict import LoanPredictor
    from financials import calculate_emi, calculate_dti
except ImportError as e:
    st.error(f"Error importing modules: {e}. Ensure you're running from the project root.")
    st.stop()

# -------------------------
# Page Configuration & State
# -------------------------
st.set_page_config(
    page_title="IntelliLoan Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False
if 'current_user' not in st.session_state:
    st.session_state['current_user'] = None

# -------------------------
# Theme & CSS Management
# -------------------------
def inject_custom_css():
    css_path = os.path.join('assets', 'style.css')
    base_css = ""
    if os.path.exists(css_path):
        with open(css_path, 'r') as f:
            base_css = f.read()
        
    theme_vars = """
    :root {
        --bg-color: #f8fafc;
        --card-bg: #ffffff;
        --text-color: #0f172a;
        --border-color: #e2e8f0;
        
        --sidebar-bg: #0f172a;
        --sidebar-text: #f8fafc;
        --sidebar-border: #334155;
        --nav-item-hover: #1e293b;
        
        /* Sidebar Active Buttons */
        --btn-primary-bg: #2563eb;  
        --btn-primary-hover: #1d4ed8; 
    }
    """

    layout_and_sidebar_css = """
    /* Core Layout */
    body, [data-testid="stAppViewContainer"], [data-testid="stAppViewBlockContainer"] { 
        background-color: var(--bg-color) !important; color: var(--text-color) !important; 
    }
    header[data-testid="stHeader"] { background-color: var(--bg-color) !important; }
    
    /* Main Canvas Text */
    h1, h2, h3, h4, h5, h6, p, label, div[data-testid="stMetricValue"], div[data-testid="stMetricLabel"] { 
        color: var(--text-color) !important; 
    }
    
    /* Sidebar Background */
    [data-testid="stSidebar"] { 
        background-color: var(--sidebar-bg) !important; 
        border-right: 1px solid var(--sidebar-border) !important;
    }
    
    /* Force Sidebar Title & Text visibility */
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3, 
    [data-testid="stSidebar"] p, 
    [data-testid="stSidebar"] label { 
        color: var(--sidebar-text) !important; 
    }

    /* ============================================================
       0. SIDEBAR COLLAPSE BUTTON FIX
       ============================================================ */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebar"] button[kind="header"] {
        background-color: #334155 !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }
    [data-testid="stSidebarCollapseButton"] svg,
    [data-testid="stSidebar"] button[kind="header"] svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    [data-testid="stSidebarCollapseButton"]:hover,
    [data-testid="stSidebar"] button[kind="header"]:hover {
        background-color: #475569 !important;
    }

    /* ============================================================
       1. SIDEBAR NAVIGATION & LOGOUT BUTTONS
       ============================================================ */
    
    /* Active Navigation Tab */
    [data-testid="stSidebar"] button[kind="primary"] {
        background-color: #2563eb !important; 
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2) !important;
    }
    [data-testid="stSidebar"] button[kind="primary"]:hover {
        background-color: #1d4ed8 !important; 
    }

    /* Inactive Navigation Tabs */
    [data-testid="stSidebar"] button[kind="secondary"] {
        background-color: transparent !important;
        color: #94a3b8 !important; 
        border: 1px solid transparent !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] button[kind="secondary"]:hover {
        background-color: #1e293b !important; 
        color: #f8fafc !important;
    }

    /* Explicitly target the Logout Button (the very last element in the sidebar) */
    [data-testid="stSidebar"] div.element-container:last-child button {
        background-color: transparent !important;
        color: #ef4444 !important;
        border: 1px solid #ef4444 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] div.element-container:last-child button:hover {
        background-color: #ef4444 !important; 
        color: #ffffff !important;
    }

    /* ============================================================
       2. WORKSPACE BUTTONS (ADAPTIVE THEME STYLE)
       ============================================================ */
    
    /* Standard Buttons */
    .stMain button {
        background-color: var(--card-bg) !important;
        color: var(--text-color) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
        transition: all 0.2s ease-in-out !important;
    }
    .stMain button p { color: var(--text-color) !important; font-weight: 600 !important; }
    
    .stMain button:hover {
        border-color: var(--btn-primary-bg) !important;
        color: var(--btn-primary-bg) !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
    }
    .stMain button:hover p { color: var(--btn-primary-bg) !important; }

    /* Primary Actions (Form Submit & Primary Buttons) */
    .stMain div[data-testid="stFormSubmitButton"] > button,
    .stMain button[kind="primary"] {
        background-color: var(--btn-primary-bg) !important;
        color: #ffffff !important;
        border: 1px solid var(--btn-primary-bg) !important;
    }
    .stMain div[data-testid="stFormSubmitButton"] > button p,
    .stMain button[kind="primary"] p { color: #ffffff !important; }
    
    .stMain div[data-testid="stFormSubmitButton"] > button:hover,
    .stMain button[kind="primary"]:hover {
        background-color: var(--btn-primary-hover) !important;
        border-color: var(--btn-primary-hover) !important;
        color: #ffffff !important;
    }
    .stMain div[data-testid="stFormSubmitButton"] > button:hover p,
    .stMain button[kind="primary"]:hover p { color: #ffffff !important; }

    /* ============================================================
       3. INPUT FIELDS VISIBILITY FIX
       ============================================================ */
    div[data-baseweb="input"] > div {
        background-color: var(--card-bg) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="input"] > div:focus-within {
        border-color: var(--btn-primary-bg) !important;
        box-shadow: 0 0 0 1px var(--btn-primary-bg) !important;
    }
    div[data-baseweb="input"] input {
        color: var(--text-color) !important;
        background-color: transparent !important;
    }
    /* ============================================================
       3. DARK MODE TOGGLE PILL FIX
       ============================================================ */
    [data-testid="stSidebar"] [data-testid="stToggle"] div[role="switch"] {
        background-color: #64748b !important; border-radius: 99px !important;
    }
    [data-testid="stSidebar"] [data-testid="stToggle"] div[role="switch"][aria-checked="true"] {
        background-color: var(--btn-primary-bg) !important;
    }
    [data-testid="stSidebar"] [data-testid="stToggle"] [data-testid="stWidgetLabel"] p {
        font-weight: 600 !important;
    }

    /* Banner Styling */
    .title-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important;
        border-radius: 12px !important; padding: 24px !important;
        text-align: center !important; margin-bottom: 24px !important;
    }
    .title-banner h1, .title-banner h1 * {
        color: #ffffff !important; font-size: 2.1rem !important; font-weight: 700 !important; margin-bottom: 8px !important;
    }
    .title-banner p, .title-banner p * {
        color: #cbd5e1 !important; font-size: 1.05rem !important; margin: 0 !important;
    }
    """
        
    st.markdown(f"<style>{base_css}\n{theme_vars}\n{layout_and_sidebar_css}</style>", unsafe_allow_html=True)
# -------------------------
# UI Helper Functions
# -------------------------
def create_gauge_chart(prob, theme='light'):
    color = "#ef4444" if prob < 40 else "#f59e0b" if prob < 70 else "#10b981"
    text_color = "#f8fafc" if theme == 'dark' else "#0f172a"
    paper_color = "#1e293b" if theme == 'dark' else "#ffffff"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=prob,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Approval Probability", 'font': {'size': 20, 'color': text_color}},
        number={'suffix': "%", 'font': {'size': 40, 'color': text_color}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': text_color},
            'bar': {'color': color},
            'bgcolor': "rgba(0,0,0,0.05)",
            'borderwidth': 1,
            'bordercolor': text_color,
            'steps': [
                {'range': [0, 40], 'color': 'rgba(239, 68, 68, 0.2)'},
                {'range': [40, 70], 'color': 'rgba(245, 158, 11, 0.2)'},
                {'range': [70, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
            ],
            'threshold': {'line': {'color': text_color, 'width': 4}, 'thickness': 0.75, 'value': prob}
        }
    ))
    
    fig.update_layout(
        paper_bgcolor=paper_color, plot_bgcolor=paper_color,
        margin=dict(l=20, r=20, t=50, b=20), height=280,
        font={'color': text_color, 'family': "Inter, sans-serif"}
    )
    return fig

# -------------------------
# Load Machine Learning Model
# -------------------------
@st.cache_resource
def load_ml_predictor():
    try:
        return LoanPredictor()
    except Exception:
        return None

predictor = load_ml_predictor()
if not predictor:
    st.error("Model artifacts not found. Please train the model using `python src/train.py`.")
    st.stop()

# -------------------------
# Sidebar Layout & Navigation
# -------------------------
inject_custom_css()
theme_str = 'light'

# Initialize default page in session state
if 'current_page' not in st.session_state:
    st.session_state['current_page'] = "Profile Evaluation"

selected_page = st.session_state['current_page']

if not st.session_state['authenticated']:
    st.sidebar.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h2 style='color: var(--sidebar-text); font-weight: 700; margin-bottom: 8px;'>IntelliLoan</h2>
        <p style='color: var(--sidebar-text); font-size: 0.95rem; line-height: 1.5; opacity: 0.8;'>
            Automated Credit Underwriting & Risk Profiling system. Securely log in to access AI-driven loan evaluations and batch processing features.
        </p>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.title("IntelliLoan Settings")
    st.sidebar.markdown(
        "<p style='font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; margin: 12px 0 6px 0; opacity: 0.7;'>Navigation</p>", 
        unsafe_allow_html=True
    )
    
    nav_options = [
        "Profile Evaluation",
        "Scenario & Sensitivity Analysis",
        "Batch Processing",
        "My Profile & History"
    ]
    
    # Generate native Streamlit buttons instead of a Radio menu
    for page in nav_options:
        # If the page is the one currently selected, make it a "primary" (Solid Blue) button
        btn_type = "primary" if st.session_state['current_page'] == page else "secondary"
        
        if st.sidebar.button(page, use_container_width=True, type=btn_type, key=f"nav_{page}"):
            st.session_state['current_page'] = page
            st.rerun() # Refresh app immediately to apply the blue highlight

    st.sidebar.markdown("<div style='height: 25vh;'></div>", unsafe_allow_html=True)
    st.sidebar.markdown("<hr style='border-color: #334155; margin: 16px 0;'>", unsafe_allow_html=True)
    st.sidebar.markdown(f"<div style='text-align: center; color: #94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Logged in as<br><b style='color: #f8fafc; font-size: 1.1rem;'>{st.session_state['current_user']['full_name']}</b></div>", unsafe_allow_html=True)
    
    if st.sidebar.button("Log Out", use_container_width=True, key="sidebar_logout_btn"):
        st.session_state['authenticated'] = False
        st.session_state['current_user'] = None
        st.session_state.pop('access_token', None)
        st.session_state.pop('refresh_token', None)
        try:
            supabase.auth.sign_out()
        except:
            pass
        st.rerun()
# -------------------------
# Main Application Flow
# -------------------------
if True:
    st.markdown("""
    <div class="title-banner" style="margin-bottom: 24px;">
        <h1>IntelliLoan Analytics Engine</h1>
        <p>Automated Credit Underwriting & Risk Profiling Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

    # --- SUBPAGE 1: Single Applicant Evaluation ---
    if selected_page == "Profile Evaluation":
        st.markdown('<div class="custom-card"><h3 class="section-title">Applicant Demographics & Financials</h3>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        cibil = c1.number_input("CIBIL Score", min_value=300, max_value=900, value=650, step=10, key="t1_cibil")
        income_lakhs = c2.number_input("Annual Income (Lakhs)", 1.0, 500.0, 40.0, step=2.0, key="t1_inc")
        loan_lakhs = c3.number_input("Loan Amount (Lakhs)", 1.0, 1000.0, 120.0, step=5.0, key="t1_loan")
        term = c4.slider("Loan Term (Years)", 2, 30, 10, key="t1_term")
        interest_rate = c4.slider("Interest Rate (%)", 5.0, 25.0, 9.5, step=0.1, key="t1_interest")
        
        c5, c6, c7, c8 = st.columns(4)
        res_asset_l = c5.number_input("Residential Assets (Lakhs)", 0.0, 1000.0, 30.0, key="t1_res")
        com_asset_l = c6.number_input("Commercial Assets (Lakhs)", 0.0, 1000.0, 10.0, key="t1_com")
        lux_asset_l = c7.number_input("Luxury Assets (Lakhs)", 0.0, 1000.0, 10.0, key="t1_lux")
        bank_asset_l = c8.number_input("Bank Assets (Lakhs)", 0.0, 1000.0, 20.0, key="t1_bank")
        
        c9, c10, c11 = st.columns(3)
        education = c9.selectbox("Education", ["Graduate", "Not Graduate"], key="t1_edu")
        self_emp = c10.selectbox("Self-Employed", ["No", "Yes"], key="t1_self")
        deps = c11.selectbox("Dependents", [0, 1, 2, 3, 4, 5], key="t1_dep")
        st.markdown('</div>', unsafe_allow_html=True)
    
        app_data = {
            'cibil_score': int(cibil),
            'income_annum': int(income_lakhs * 100000),
            'loan_amount': int(loan_lakhs * 100000),
            'loan_term': int(term),
            'residential_assets_value': int(res_asset_l * 100000),
            'commercial_assets_value': int(com_asset_l * 100000),
            'luxury_assets_value': int(lux_asset_l * 100000),
            'bank_asset_value': int(bank_asset_l * 100000),
            'education': education,
            'self_employed': self_emp,
            'no_of_dependents': int(deps)
        }
        
        if st.button("Evaluate Profile", use_container_width=True, type="primary", key="eval_btn"):
            result = predictor.predict(app_data, interest_rate=interest_rate)
            expl = result['explanation']
            
            try:
                total_ass = app_data['residential_assets_value'] + app_data['commercial_assets_value'] + app_data['luxury_assets_value'] + app_data['bank_asset_value']
                
                supabase.table("loan_history").insert({
                    "user_id": st.session_state['user_id'],
                    "income_annum": app_data['income_annum'],
                    "loan_amount": app_data['loan_amount'],
                    "loan_term": app_data['loan_term'],
                    "cibil_score": app_data['cibil_score'],
                    "total_assets": total_ass,
                    "predicted_status": result['prediction'],
                    "approval_probability": result['approval_probability']
                }).execute()
            except Exception as e:
                st.warning(f"Could not save prediction history: {e}")
                
            st.markdown('<div class="custom-card"><h3 class="section-title">Decision Output & Metrics</h3>', unsafe_allow_html=True)
            r1, r2 = st.columns([2, 3])
            
            with r1:
                if result['prediction'] == 'Approved':
                    st.markdown('<div class="result-approved"><h3>Approved</h3><p>Applicant meets automated underwriting criteria.</p></div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="result-rejected"><h3>Rejected</h3><p>Applicant carries elevated credit risk.</p></div>', unsafe_allow_html=True)
                    
                fig = create_gauge_chart(result['approval_probability'], theme_str)
                st.plotly_chart(fig, use_container_width=True, key="single_eval_gauge")
                
            with r2:
                st.write("#### Financial Health Dashboard")
                st.write(f"**Estimated Monthly EMI:** ₹{expl['emi']:,.2f}")
                dti = expl['dti']
                dti_color = "var(--danger-text)" if dti > 40 else "var(--success-text)"
                st.markdown(f"**Debt-to-Income (DTI) Ratio:** <span style='color:{dti_color};font-weight:bold;font-size:1.1rem;'>{dti:.1f}%</span>", unsafe_allow_html=True)
                
                st.write("#### Positive Drivers")
                for pdriver in expl['positive']:
                    st.markdown(f'<div class="factor-item factor-positive">[+] {pdriver}</div>', unsafe_allow_html=True)
                    
                st.write("#### Risk Factors")
                if expl['negative']:
                    for ndriver in expl['negative']:
                        st.markdown(f'<div class="factor-item factor-negative">[-] {ndriver}</div>', unsafe_allow_html=True)
                else:
                    st.write("No major risk factors detected.")
                    
            st.markdown('</div>', unsafe_allow_html=True)
            
            if predictor.metadata and 'feature_importances' in predictor.metadata:
                st.markdown('<div class="custom-card"><h3 class="section-title">How the AI Made Its Decision</h3>', unsafe_allow_html=True)
                st.write("The chart below shows exactly which factors had the biggest influence on your specific loan evaluation. The longer the blue bar, the more weight the AI gave to that specific factor when deciding to approve or reject your application.")
                
                importances = predictor.metadata['feature_importances']
                raw_features = predictor.metadata['feature_names']
                
                # Clean up ugly machine learning feature names into human-readable labels
                clean_features = []
                for f in raw_features:
                    clean = f.replace('num__', '').replace('cat__', '').replace('_', ' ').title()
                    clean = clean.replace('Cibil', 'CIBIL').replace('Annum', '(Annual)').replace('Value', '')
                    clean_features.append(clean.strip())
                    
                imp_df = pd.DataFrame({'Factor': clean_features, 'Impact Weight': importances}).sort_values('Impact Weight', ascending=True).tail(8)
                
                fig_bar = px.bar(imp_df, x='Impact Weight', y='Factor', orientation='h')
                fig_bar.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font={'color': "#0f172a"},
                    margin=dict(l=20, r=20, t=20, b=20),
                    xaxis_title=None,
                    yaxis_title=None
                )
                # Hide the confusing numbers on the X axis to keep it simple
                fig_bar.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
                
                st.plotly_chart(fig_bar, use_container_width=True, key="feature_importance_plot", config={'displayModeBar': False})
                st.markdown('</div>', unsafe_allow_html=True)
    
    # --- SUBPAGE 2: Scenario & Sensitivity Analysis ---
    elif selected_page == "Scenario & Sensitivity Analysis":
        st.markdown('<div class="custom-card"><h3 class="section-title">Eligibility Optimization Studio</h3><p>Adjust parameters below to model alternative scenarios and analyze sensitivity impacts on approval probability.</p>', unsafe_allow_html=True)
        
        sc1, sc2 = st.columns([1, 1])
        with sc1:
            st.write("#### Counterfactual Profile Adjustment")
            sim_cibil = st.slider("Simulate CIBIL Score", 300, 900, 650, key="sim_cibil")
            sim_income = st.number_input("Simulate Income (Lakhs)", 1.0, 500.0, 40.0, key="sim_inc")
            sim_loan = st.number_input("Simulate Loan Amount (Lakhs)", 1.0, 1000.0, 120.0, key="sim_loan")
            sim_term = st.slider("Simulate Term", 2, 30, 10, key="sim_term")
        
        sim_data = {
            'cibil_score': int(sim_cibil),
            'income_annum': int(sim_income * 100000),
            'loan_amount': int(sim_loan * 100000),
            'loan_term': int(sim_term),
            'residential_assets_value': 3000000,
            'commercial_assets_value': 1000000,
            'luxury_assets_value': 1000000,
            'bank_asset_value': 2000000,
            'education': "Graduate",
            'self_employed': "No",
            'no_of_dependents': 0
        }
        
        with sc2:
            st.write("#### Simulated Approval Probability")
            sim_result = predictor.predict(sim_data)
            
            if sim_result['prediction'] == 'Approved':
                st.markdown('<div class="result-approved" style="padding:10px; margin-top:0;"><h3>Approved</h3></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="result-rejected" style="padding:10px; margin-top:0;"><h3>Rejected</h3></div>', unsafe_allow_html=True)
                 
            fig2 = create_gauge_chart(sim_result['approval_probability'], theme_str)
            st.plotly_chart(fig2, use_container_width=True, key="sensitivity_chart")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="custom-card"><h3 class="section-title">Interest Rate Sensitivity</h3><p>Analyze how changes in interest rates impact your Equated Monthly Installment (EMI).</p>', unsafe_allow_html=True)
        
        ir_range = st.slider("Interest Rate Range (%)", min_value=5.0, max_value=20.0, value=(7.5, 12.0), step=0.5, key="ir_slider")
        ir_min, ir_max = ir_range
        rates = np.arange(ir_min, ir_max + 0.1, 0.5)
        
        emi_data = []
        for r in rates:
            emi = calculate_emi(principal=sim_loan * 100000, annual_rate=r, tenure_years=sim_term)
            emi_data.append({"Interest Rate": round(r, 2), "Calculated EMI": emi})
        
        emi_df = pd.DataFrame(emi_data)
        
        col1, col2 = st.columns([1, 2])
        with col1:
            st.dataframe(emi_df, use_container_width=True)
        with col2:
            st.line_chart(emi_df, x="Interest Rate", y="Calculated EMI", use_container_width=True)
            
        st.markdown('</div>', unsafe_allow_html=True)
    
    # --- SUBPAGE 3: Batch Processing ---
    elif selected_page == "Batch Processing":
        st.markdown('<div class="custom-card"><h3 class="section-title">Batch Processing & Report Export</h3>', unsafe_allow_html=True)
        st.write("Upload a CSV file containing multiple applicant profiles matching the required feature schema to score them simultaneously.")
        
        expected_columns = ['cibil_score', 'income_annum', 'loan_amount', 'loan_term', 
                            'residential_assets_value', 'commercial_assets_value', 
                            'luxury_assets_value', 'bank_asset_value', 'education', 
                            'self_employed', 'no_of_dependents']
        
        template_df = pd.DataFrame(columns=expected_columns)
        st.download_button("Download CSV Template", data=template_df.to_csv(index=False), file_name="batch_template.csv", mime="text/csv", key="template_download")
        
        uploaded_file = st.file_uploader("Upload Applicant CSV", type=['csv'], key="batch_file_uploader")
        
        if uploaded_file is not None:
            batch_df = pd.read_csv(uploaded_file)
            missing_cols = [col for col in expected_columns if col not in batch_df.columns]
            
            if missing_cols:
                st.error(f"Uploaded CSV is missing required columns: {', '.join(missing_cols)}")
            else:
                st.write(f"Loaded **{len(batch_df)}** records for processing.")
                
                sync_supabase = st.checkbox("Sync Batch to Supabase Database", value=False, key="sync_supabase_cb")
                
                if st.button("Run Batch Prediction Engine", use_container_width=True, type="primary", key="batch_eval_btn"):
                    progress_text = "Processing records. Please wait."
                    my_bar = st.progress(0, text=progress_text)
                    
                    results = []
                    for i, row in batch_df.iterrows():
                        emi = calculate_emi(principal=row['loan_amount'], annual_rate=10.5, tenure_years=row['loan_term'])
                        monthly_income = row['income_annum'] / 12 if row['income_annum'] > 0 else 0
                        dti = calculate_dti(monthly_debt=emi, monthly_income=monthly_income) if monthly_income > 0 else 0
                        
                        row_dict = row.to_dict()
                        pred = predictor.predict(row_dict)
                        
                        row_dict['Calculated EMI'] = emi
                        row_dict['DTI Ratio'] = round(dti, 2)
                        row_dict['Decision Status'] = pred['prediction']
                        row_dict['Reason Details'] = pred['explanation']
                        
                        results.append(row_dict)
                        my_bar.progress((i + 1) / len(batch_df), text=f"Processed {i + 1} of {len(batch_df)} records")
                    
                    result_df = pd.DataFrame(results)
                    st.session_state['batch_result_df'] = result_df
                    st.success("Batch Prediction Complete!")
                    
                    if sync_supabase:
                        st.info("Supabase sync initiated. (Placeholder for Supabase insert logic)")
                        
            if 'batch_result_df' in st.session_state:
                result_df = st.session_state['batch_result_df']
                
                total = len(result_df)
                approved = len(result_df[result_df['Decision Status'] == 'Approved'])
                rejected = total - approved
                avg_cibil = result_df['cibil_score'].mean() if 'cibil_score' in result_df.columns else 0
                
                st.write("#### Batch Summary Metrics")
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Total Processed", total)
                k2.metric("Total Approved", approved)
                k3.metric("Total Rejected", rejected)
                k4.metric("Avg CIBIL Score", f"{avg_cibil:.0f}")
                
                st.dataframe(result_df, use_container_width=True)
                
                csv_bytes = result_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Annotated Batch Predictions (CSV)",
                    data=csv_bytes,
                    file_name="annotated_loan_approval_report.csv",
                    mime="text/csv",
                    key="download_annotated_batch_csv",
                    use_container_width=True
                )
        else:
            if 'batch_result_df' in st.session_state:
                del st.session_state['batch_result_df']
                
        st.markdown('</div>', unsafe_allow_html=True)

   # --- SUBPAGE 4: Profile & History ---
    elif selected_page == "My Profile & History":
        st.markdown('<div class="custom-card"><h3 class="section-title">My Profile & Account Settings</h3>', unsafe_allow_html=True)
        
        # 1. Use the new Supabase session state ID
        user_id = st.session_state['user_id']
        
        # 2. Fetch profile data securely from Supabase
        try:
            profile_res = supabase.table("user_profiles").select("*").eq("id", user_id).execute()
            profile_data = profile_res.data[0] if profile_res.data else None
        except Exception:
            profile_data = None
        
        if profile_data:
            pc1, pc2 = st.columns([1, 2])
            with pc1:
                st.write(f"**Full Name:** {profile_data.get('full_name', 'N/A')}")
                st.write(f"**Email:** {profile_data.get('email', 'N/A')}")
                st.write(f"**Subscription Tier:** {profile_data.get('subscription_tier', 'free').upper()}")
                st.write(f"**Member Since:** {str(profile_data.get('created_at', 'N/A'))[:10]}")
                
            with pc2:
                with st.form("update_profile_form"):
                    st.write("#### Update Profile")
                    upd_name = st.text_input("Full Name", value=profile_data.get('full_name', ''))
                    upd_pass = st.text_input("New Password (Leave blank to keep current)", type="password")
                    
                    if st.form_submit_button("Save Changes", use_container_width=True):
                        try:
                            # Update name in the public profiles table
                            if upd_name != profile_data.get('full_name'):
                                supabase.table("user_profiles").update({"full_name": upd_name}).eq("id", user_id).execute()
                                st.session_state['full_name'] = upd_name
                            
                            # Update password securely via Auth API if provided
                            if upd_pass:
                                supabase.auth.update_user({"password": upd_pass})
                                
                            st.success("Profile updated successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error updating profile: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="custom-card"><h3 class="section-title">My Application History</h3>', unsafe_allow_html=True)
        
        # 3. Fetch history securely with Row-Level Security
        try:
            history_res = supabase.table("loan_history").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
            history_df = pd.DataFrame(history_res.data)
        except Exception:
            history_df = pd.DataFrame()
        
        if history_df.empty:
            st.info("You have not run any loan evaluations yet. Head over to the Profile Evaluation tab to get started.")
        else:
            total_apps = len(history_df)
            total_approved = len(history_df[history_df['predicted_status'] == 'Approved'])
            approval_rate = (total_approved / total_apps) * 100 if total_apps > 0 else 0
            avg_cibil_hist = history_df['cibil_score'].mean() if 'cibil_score' in history_df.columns else 0
            
            hc1, hc2, hc3 = st.columns(3)
            hc1.metric("Total Evaluations Run", total_apps)
            hc2.metric("Your Approval Rate", f"{approval_rate:.1f}%")
            hc3.metric("Average Assessed CIBIL", f"{avg_cibil_hist:.0f}")
            
            st.write("#### Detailed Log")
            display_df = history_df.copy()
            
            available_cols = [c for c in ['created_at', 'predicted_status', 'approval_probability', 'income_annum', 'loan_amount', 'cibil_score'] if c in display_df.columns]
            display_df = display_df[available_cols]
            
            if 'predicted_status' in display_df.columns:
                display_df['predicted_status'] = display_df['predicted_status'].apply(lambda x: "Approved" if str(x).lower() == 'approved' else "Rejected")
            if 'approval_probability' in display_df.columns:
                display_df['approval_probability'] = display_df['approval_probability'].apply(lambda x: f"{float(x):.1f}%" if pd.notnull(x) else "N/A")
            if 'income_annum' in display_df.columns:
                display_df['income_annum'] = display_df['income_annum'].apply(lambda x: f"₹{int(x):,}" if pd.notnull(x) else "N/A")
            if 'loan_amount' in display_df.columns:
                display_df['loan_amount'] = display_df['loan_amount'].apply(lambda x: f"₹{int(x):,}" if pd.notnull(x) else "N/A")
            
            st.dataframe(display_df, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)