import sqlite3
import random
import hmac
import secrets
import hashlib
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st


# ==============================================================================
# BUILT-IN PBKDF2-SHA256 PASSWORD HASHING
# ==============================================================================
def generate_password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 260000)
    return f"pbkdf2:sha256:260000${salt}${dk.hex()}"


def check_password_hash(pwhash: str, password: str) -> bool:
    try:
        method, salt, hashval = pwhash.split("$", 2)
        iterations = int(method.split(":")[-1])
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
        return hmac.compare_digest(dk.hex(), hashval)
    except Exception:
        return False


# ==============================================================================
# PAGE CONFIGURATION & CUSTOM UI STYLING (Matches Section 4.5 Screenshots)
# ==============================================================================
st.set_page_config(
    page_title="Smart Agriculture Monitoring System | IoT",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Global Light Canvas */
    .stApp {
        background-color: #f4f7f6;
        color: #1e293b;
    }
    header[data-testid="stHeader"] {
        background-color: transparent;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1300px;
    }

    /* Deep Forest-Green Sidebar matching Fig 4.5.2 - 4.5.4 */
    section[data-testid="stSidebar"] {
        background-color: #063723 !important;
        border-right: 1px solid #0a4d32;
    }
    section[data-testid="stSidebar"] * {
        color: #ecfdf5 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button {
        background-color: transparent;
        color: #d1fae5 !important;
        border: 1px solid transparent;
        border-radius: 8px;
        text-align: left;
        justify-content: flex-start;
        padding: 10px 16px;
        font-weight: 500;
        font-size: 15px;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        background-color: rgba(25, 135, 84, 0.35);
        border-color: rgba(52, 211, 153, 0.35);
        color: #ffffff !important;
    }

    /* Primary Green Buttons */
    div.stButton > button {
        background-color: #198754;
        color: #ffffff !important;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 18px;
    }
    div.stButton > button:hover {
        background-color: #146c43;
        color: #ffffff !important;
    }

    /* Top Header Bar */
    .top-user-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 18px;
    }
    .page-heading {
        font-size: 28px;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .page-sub {
        font-size: 14px;
        color: #64748b;
        margin: 2px 0 0 0;
    }
    .user-chip {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 999px;
        padding: 6px 16px;
        display: inline-flex;
        align-items: center;
        gap: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        font-size: 13px;
        color: #0f172a;
    }

    /* KPI Cards (Fig 4.5.2) */
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        margin-bottom: 14px;
    }
    .kpi-top {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 8px;
    }
    .kpi-icon {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
    }
    .kpi-label {
        font-size: 14px;
        font-weight: 600;
        color: #475569;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 800;
        color: #0f172a;
        margin: 2px 0 8px 0;
    }
    .badge-optimal {
        background: #dcfce7;
        color: #15803d;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }
    .badge-normal {
        background: #dbeafe;
        color: #1d4ed8;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }
    .badge-warn {
        background: #fef3c7;
        color: #b45309;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }
    .badge-danger {
        background: #fee2e2;
        color: #b91c1c;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }

    /* White Content Panel */
    .panel-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px 22px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        margin-bottom: 16px;
    }

    /* Weather Card (Fig 4.5.2 Right Panel) */
    .weather-card {
        background: linear-gradient(180deg, #ffffff 0%, #f0fdf4 65%, #bbf7d0 100%);
        border: 1px solid #dcfce7;
        border-radius: 14px;
        padding: 20px 22px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }

    /* Alert Rows (Fig 4.5.4) */
    .alert-row {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }
    .alert-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .alert-circle {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        font-weight: bold;
    }

    /* Login Hero Left Panel (Fig 4.5.1) */
    .login-hero {
        background: linear-gradient(180deg, rgba(6,55,35,0.35) 0%, rgba(6,55,35,0.85) 100%),
                    url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1400&q=80') center/cover no-repeat;
        border-radius: 16px;
        padding: 36px;
        min-height: 520px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        color: #ffffff;
        box-shadow: 0 8px 24px rgba(6,55,35,0.18);
    }
    .login-hero h2, .login-hero p, .login-hero span {
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

DATABASE = "smart_agriculture_iot.db"


# ==============================================================================
# DATABASE SETUP (Section 3.4.3: Tables 3.1 - 3.4 + Alerts)
# ==============================================================================
def get_conn():
    conn = sqlite3.connect(DATABASE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    db = get_conn()
    cur = db.cursor()

    # Table 3.1: Sensor Readings Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sensor_readings (
        reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
        soil_moisture REAL NOT NULL,
        temperature REAL NOT NULL,
        humidity REAL NOT NULL,
        soil_ph REAL DEFAULT 6.8,
        water_level REAL NOT NULL,
        reading_date TEXT NOT NULL,
        reading_time TEXT NOT NULL
    )
    """)

    # Table 3.2: Irrigation Control Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS irrigation_control (
        irrigation_id INTEGER PRIMARY KEY AUTOINCREMENT,
        reading_id INTEGER,
        moisture_threshold REAL NOT NULL,
        pump_status TEXT NOT NULL,
        activation_reason TEXT NOT NULL,
        irrigation_date TEXT NOT NULL,
        irrigation_time TEXT NOT NULL,
        FOREIGN KEY (reading_id) REFERENCES sensor_readings(reading_id)
    )
    """)

    # Table 3.3: Users Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT DEFAULT 'Active'
    )
    """)

    # Table 3.4: System Settings Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS system_settings (
        setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
        moisture_min REAL NOT NULL,
        moisture_max REAL NOT NULL,
        water_level_min REAL NOT NULL,
        sampling_interval INTEGER NOT NULL,
        auto_irrigation INTEGER DEFAULT 1,
        updated_at TEXT NOT NULL
    )
    """)

    # Alerts & Notifications Table (Fig 4.5.4)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        severity TEXT NOT NULL CHECK(severity IN ('High', 'Medium', 'Info', 'Low')),
        created_at TEXT NOT NULL
    )
    """)

    # Seed Initial Users (Table 3.3)
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (full_name, username, password, role, status) VALUES (?, ?, ?, ?, ?)",
            ("John Farmer", "john.farmer@smartagri.io", generate_password_hash("farmer123"), "Farmer", "Active")
        )
        cur.execute(
            "INSERT INTO users (full_name, username, password, role, status) VALUES (?, ?, ?, ?, ?)",
            ("Idiahi Isaiah Osemudiame", "admin", generate_password_hash("farmer123"), "Farm Administrator", "Active")
        )

    # Seed System Settings (Table 3.4)
    cur.execute("SELECT COUNT(*) FROM system_settings")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO system_settings (moisture_min, moisture_max, water_level_min, sampling_interval, auto_irrigation, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (40.0, 75.0, 20.0, 15, 1, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

    # Seed 7-Day Historical Sensor Readings matching Fig 4.5.2 (ending at 68%, 28°C, 72%, pH 6.8)
    cur.execute("SELECT COUNT(*) FROM sensor_readings")
    if cur.fetchone()[0] == 0:
        base_dt = datetime.now()
        sample_series = [
            (6, 43.0, 27.2, 68.0, 6.7, 88.0),
            (5, 58.0, 28.0, 70.0, 6.8, 86.0),
            (4, 54.0, 29.1, 66.0, 6.8, 84.0),
            (3, 50.0, 28.5, 69.0, 6.7, 82.0),
            (2, 57.0, 27.8, 71.0, 6.8, 80.0),
            (1, 64.0, 28.2, 73.0, 6.8, 79.0),
            (0, 68.0, 28.0, 72.0, 6.8, 78.0),
        ]
        last_rid = None
        for days_ago, sm, temp, hum, ph, wl in sample_series:
            dt = base_dt - timedelta(days=days_ago)
            cur.execute("""
                INSERT INTO sensor_readings (soil_moisture, temperature, humidity, soil_ph, water_level, reading_date, reading_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (sm, temp, hum, ph, wl, dt.strftime("%Y-%m-%d"), dt.strftime("%I:%M %p")))
            last_rid = cur.lastrowid

        cur.execute("""
            INSERT INTO irrigation_control (reading_id, moisture_threshold, pump_status, activation_reason, irrigation_date, irrigation_time)
            VALUES (?, 40.0, 'OFF', 'Soil moisture (68.0%) within optimal range (40% - 75%)', ?, ?)
        """, (last_rid, base_dt.strftime("%Y-%m-%d"), base_dt.strftime("%I:%M %p")))

    # Seed Alerts matching Fig 4.5.4
    cur.execute("SELECT COUNT(*) FROM alerts")
    if cur.fetchone()[0] == 0:
        now = datetime.now()
        seed_alerts = [
            ("Soil Moisture Low", "Soil moisture level dropped to 32% in Field A. Consider irrigation.", "High", (now - timedelta(hours=2)).strftime("%Y-%m-%d %I:%M %p")),
            ("Temperature High", "Temperature reached 34°C in Field B. Monitor crop health.", "Medium", (now - timedelta(hours=5)).strftime("%Y-%m-%d %I:%M %p")),
            ("System Online", "All ESP32 & DHT22/Soil sensors are working properly.", "Info", (now - timedelta(hours=8)).strftime("%Y-%m-%d %I:%M %p")),
            ("Rain Forecast", "Light rain is expected in your area tomorrow. Auto-irrigation calibrated.", "Info", (now - timedelta(hours=12)).strftime("%Y-%m-%d %I:%M %p")),
            ("Crop Health Good", "No signs of pest or disease stress detected in Field A.", "Low", (now - timedelta(days=1)).strftime("%Y-%m-%d %I:%M %p")),
        ]
        for title, desc, sev, ts in seed_alerts:
            cur.execute("INSERT INTO alerts (title, description, severity, created_at) VALUES (?, ?, ?, ?)", (title, desc, sev, ts))

    db.commit()
    db.close()


init_db()

if "user" not in st.session_state:
    st.session_state.user = None
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"


# ==============================================================================
# HELPER: PROCESS NEW SENSOR TELEMETRY & AUTOMATED IRRIGATION LOGIC (Fig 3.8.1)
# ==============================================================================
def record_telemetry_and_evaluate(soil_moisture: float, temperature: float, humidity: float, soil_ph: float, water_level: float):
    db = get_conn()
    cur = db.cursor()
    settings = cur.execute("SELECT * FROM system_settings ORDER BY setting_id DESC LIMIT 1").fetchone()
    now = datetime.now()
    r_date = now.strftime("%Y-%m-%d")
    r_time = now.strftime("%I:%M %p")
    ts_full = f"{r_date} {r_time}"

    cur.execute("""
        INSERT INTO sensor_readings (soil_moisture, temperature, humidity, soil_ph, water_level, reading_date, reading_time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (soil_moisture, temperature, humidity, soil_ph, water_level, r_date, r_time))
    rid = cur.lastrowid

    # Automated Irrigation Control Decision Engine (Section 3.4.2 B & Flowchart 3.8.1)
    m_min = settings["moisture_min"]
    m_max = settings["moisture_max"]
    w_min = settings["water_level_min"]
    auto_on = bool(settings["auto_irrigation"])

    if water_level < w_min:
        pump_status = "OFF"
        reason = f"Safety Lock: Reservoir water level ({water_level:.1f}%) below minimum ({w_min:.1f}%)"
        cur.execute("INSERT INTO alerts (title, description, severity, created_at) VALUES (?, ?, 'High', ?)",
                    ("Irrigation Tank Water Low", f"Reservoir level dropped to {water_level:.1f}%. Pump inhibited to prevent dry-run.", ts_full))
    elif soil_moisture < m_min:
        if auto_on:
            pump_status = "ON"
            reason = f"Auto-Triggered: Soil moisture ({soil_moisture:.1f}%) fell below threshold ({m_min:.1f}%)"
        else:
            pump_status = "OFF"
            reason = f"Manual Mode: Soil moisture ({soil_moisture:.1f}%) below threshold ({m_min:.1f}%)"
        cur.execute("INSERT INTO alerts (title, description, severity, created_at) VALUES (?, ?, 'High', ?)",
                    ("Soil Moisture Low", f"Soil moisture dropped to {soil_moisture:.1f}%. Relay pump status: {pump_status}.", ts_full))
    elif soil_moisture >= m_max:
        pump_status = "OFF"
        reason = f"Target Reached: Soil moisture ({soil_moisture:.1f}%) reached upper threshold ({m_max:.1f}%)"
    else:
        pump_status = "OFF"
        reason = f"Optimal Moisture ({soil_moisture:.1f}%) within configured band ({m_min:.0f}% - {m_max:.0f}%)"

    if temperature >= 33.5:
        cur.execute("INSERT INTO alerts (title, description, severity, created_at) VALUES (?, ?, 'Medium', ?)",
                    ("Temperature High", f"Ambient temperature reached {temperature:.1f}°C. Monitor crop transpiration.", ts_full))

    cur.execute("""
        INSERT INTO irrigation_control (reading_id, moisture_threshold, pump_status, activation_reason, irrigation_date, irrigation_time)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (rid, m_min, pump_status, reason, r_date, r_time))

    db.commit()
    db.close()
    return pump_status, reason


# ==============================================================================
# PAGE 0: LOGIN & SIGN UP PAGE (Fig 4.5.1)
# ==============================================================================
def render_login_page():
    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([1.15, 1], gap="large")

    with col_left:
        st.markdown("""
        <div class="login-hero">
            <div style="display:flex; align-items:center; gap:12px;">
                <div style="background:#198754; width:42px; height:42px; border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:22px;">🌱</div>
                <div>
                    <div style="font-size:20px; font-weight:700; line-height:1.1;">Smart Agriculture</div>
                    <div style="font-size:15px; opacity:0.95;">Monitoring System</div>
                </div>
            </div>
            <div>
                <h2 style="font-size:32px; font-weight:700; margin-bottom:8px;">Smarter Farming<br>for a Greener Future</h2>
                <p style="font-size:15px; letter-spacing:1.5px; opacity:0.92;">Monitor &nbsp;&bull;&nbsp; Analyze &nbsp;&bull;&nbsp; Grow</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown("""
        <div class="panel-card" style="padding:32px;">
            <h2 style="margin:0 0 6px 0; color:#0f172a; font-size:28px;">Welcome Back!</h2>
            <p style="color:#64748b; margin-bottom:20px; font-size:14px;">Login to your account to access your farm data and keep your crops healthy.</p>
        """, unsafe_allow_html=True)

        tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Sign Up"])
        with tab_login:
            with st.form("login_form"):
                uname = st.text_input("Email or Username", value="john.farmer@smartagri.io").strip().lower()
                pwd = st.text_input("Password", type="password", value="farmer123")
                st.checkbox("Remember me", value=True)
                if st.form_submit_button("Login", use_container_width=True):
                    db = get_conn()
                    user = db.execute("SELECT * FROM users WHERE username = ? AND status = 'Active'", (uname,)).fetchone()
                    db.close()
                    if user and check_password_hash(user["password"], pwd):
                        st.session_state.user = dict(user)
                        st.session_state.nav_page = "Dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
            st.caption("Demo Login: `john.farmer@smartagri.io` / `farmer123`")

        with tab_signup:
            with st.form("signup_form"):
                full_name = st.text_input("Full Name*")
                new_user = st.text_input("Email or Username*").strip().lower()
                new_pass = st.text_input("Password (min 6 chars)*", type="password")
                role = st.selectbox("Role", ["Farmer", "Agronomist", "Farm Administrator"])
                if st.form_submit_button("Create Account", use_container_width=True):
                    if full_name and new_user and len(new_pass) >= 6:
                        db = get_conn()
                        if db.execute("SELECT user_id FROM users WHERE username = ?", (new_user,)).fetchone():
                            st.error("Username already exists.")
                        else:
                            db.execute(
                                "INSERT INTO users (full_name, username, password, role, status) VALUES (?, ?, ?, ?, 'Active')",
                                (full_name, new_user, generate_password_hash(new_pass), role)
                            )
                            db.commit()
                            st.success("Account created! Switch to the Login tab to sign in.")
                        db.close()
                    else:
                        st.error("Please fill all fields (password at least 6 characters).")

        st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# AUTHENTICATED SHELL: SIDEBAR & TOP BAR
# ==============================================================================
if not st.session_state.user:
    render_login_page()
    st.stop()

with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; padding:6px 4px 18px 4px;">
        <div style="background:#198754; width:36px; height:36px; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:18px;">🌱</div>
        <div>
            <div style="font-size:16px; font-weight:700; line-height:1.15;">Smart Agriculture</div>
            <div style="font-size:13px; opacity:0.85;">Monitoring System</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    menu_items = [
        ("🏠  Dashboard", "Dashboard"),
        ("📡  Sensors", "Sensors"),
        ("📄  Reports", "Reports"),
        ("🔔  Alerts", "Alerts"),
        ("⚙️  Settings", "Settings"),
    ]
    for label, key in menu_items:
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state.nav_page = key
            st.rerun()

    st.markdown("<div style='height:180px;'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; padding:12px 6px; border-top:1px solid rgba(255,255,255,0.12);">
        <span style="font-size:22px;">🌿</span>
        <div style="font-size:12px; line-height:1.3; opacity:0.9;">Better Data<br>Better Harvests</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚪  Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

# Fetch latest state from DB
db = get_conn()
latest = db.execute("SELECT * FROM sensor_readings ORDER BY reading_id DESC LIMIT 1").fetchone()
latest_irrig = db.execute("SELECT * FROM irrigation_control ORDER BY irrigation_id DESC LIMIT 1").fetchone()
settings = db.execute("SELECT * FROM system_settings ORDER BY setting_id DESC LIMIT 1").fetchone()
alert_count = db.execute("SELECT COUNT(*) FROM alerts WHERE severity IN ('High', 'Medium')").fetchone()[0]
db.close()

today_label = datetime.now().strftime("%b %d, %Y")
user_name = st.session_state.user["full_name"]
user_role = st.session_state.user["role"]

st.markdown(f"""
<div class="top-user-bar">
    <div></div>
    <div class="user-chip">
        <span>🔔 <b>{alert_count}</b></span>
        <span>&nbsp;|&nbsp;</span>
        <span>👨‍🌾 <b>{user_name}</b> <small style="color:#64748b;">({user_role})</small></span>
        <span>&nbsp;|&nbsp;</span>
        <span>📅 {today_label}</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ==============================================================================
# PAGE 1: DASHBOARD PAGE (Fig 4.5.2)
# ==============================================================================
def render_dashboard():
    first_name = user_name.split()[0]
    st.markdown(f"""
    <h1 class="page-heading">Dashboard</h1>
    <p class="page-sub">Welcome back, {first_name}! Here's what's happening on your farm today.</p><br>
    """, unsafe_allow_html=True)

    sm = latest["soil_moisture"]
    temp = latest["temperature"]
    hum = latest["humidity"]
    wl = latest["water_level"]

    sm_badge = '<span class="badge-optimal">Optimal</span>' if settings["moisture_min"] <= sm <= settings["moisture_max"] else '<span class="badge-danger">Needs Attention</span>'
    temp_badge = '<span class="badge-normal">Normal</span>' if temp < 33 else '<span class="badge-warn">High</span>'
    hum_badge = '<span class="badge-normal">Normal</span>'
    health_status = "Good" if (settings["moisture_min"] <= sm <= settings["moisture_max"] and temp < 33) else "Monitor"
    health_sub = "No issues" if health_status == "Good" else "Threshold alert active"

    # 4 Top KPI Cards matching Fig 4.5.2
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-icon" style="background:#dcfce7; color:#15803d;">🌱</div>
                <span class="kpi-label">Soil Moisture</span>
            </div>
            <div class="kpi-value">{sm:.0f}%</div>
            {sm_badge}
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-icon" style="background:#fee2e2; color:#dc2626;">🌡️</div>
                <span class="kpi-label">Temperature</span>
            </div>
            <div class="kpi-value">{temp:.0f}°C</div>
            {temp_badge}
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-icon" style="background:#dbeafe; color:#2563eb;">💧</div>
                <span class="kpi-label">Humidity</span>
            </div>
            <div class="kpi-value">{hum:.0f}%</div>
            {hum_badge}
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-icon" style="background:#dcfce7; color:#16a34a;">🛡️</div>
                <span class="kpi-label">Crop Health</span>
            </div>
            <div class="kpi-value">{health_status}</div>
            <span style="font-size:13px; color:#64748b;">{health_sub}</span>
        </div>
        """, unsafe_allow_html=True)

    # Middle Row: Soil Moisture Trend Chart + Weather Today & Pump Status (Fig 4.5.2)
    c_chart, c_weather = st.columns([1.8, 1])

    with c_chart:
        st.markdown('<div class="panel-card"><h4 style="margin:0 0 10px 0;">💧 Soil Moisture Trend</h4>', unsafe_allow_html=True)
        db = get_conn()
        rows = db.execute("SELECT reading_id, reading_date, reading_time, soil_moisture, temperature, humidity FROM sensor_readings ORDER BY reading_id DESC LIMIT 12").fetchall()
        db.close()
        df = pd.DataFrame([dict(r) for r in reversed(rows)])
        df["Timestamp"] = df["reading_date"].str[5:] + " " + df["reading_time"]
        chart_df = df.set_index("Timestamp")[["soil_moisture"]].rename(columns={"soil_moisture": "Soil Moisture (%)"})
        st.area_chart(chart_df, color="#198754", height=250)
        st.markdown("</div>", unsafe_allow_html=True)

    with c_weather:
        st.markdown(f"""
        <div class="weather-card">
            <div style="font-size:15px; font-weight:700; color:#0f172a; margin-bottom:10px;">Weather Today</div>
            <div style="display:flex; align-items:center; gap:14px; margin-bottom:14px;">
                <span style="font-size:38px;">⛅</span>
                <div>
                    <div style="font-size:30px; font-weight:800; color:#0f172a; line-height:1;">{temp:.0f}°C</div>
                    <div style="font-size:13px; color:#475569;">Partly Cloudy</div>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:13px; color:#334155; border-top:1px solid #cbd5e1; padding-top:10px;">
                <div>💧 Humidity<br><b>{hum:.0f}%</b></div>
                <div>🌬️ Wind<br><b>12 km/h</b></div>
                <div>🌧️ Tank Water<br><b>{wl:.0f}%</b></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        pump_state = latest_irrig["pump_status"] if latest_irrig else "OFF"
        pump_color = "#15803d" if pump_state == "ON" else "#475569"
        st.markdown(f"""
        <div class="panel-card" style="padding:16px 18px;">
            <div style="font-size:14px; font-weight:700; color:#0f172a;">🚰 Irrigation Relay Actuator</div>
            <div style="font-size:20px; font-weight:800; color:{pump_color}; margin:4px 0;">PUMP: {pump_state}</div>
            <div style="font-size:12px; color:#64748b;">{latest_irrig['activation_reason'] if latest_irrig else ''}</div>
        </div>
        """, unsafe_allow_html=True)

    # Bottom Interactive ESP32 Hardware Telemetry Simulator & Manual Pump Override
    st.markdown('<div class="panel-card"><h4 style="margin:0 0 8px 0;">🔌 Live ESP32 IoT Node Simulator & Pump Control</h4>', unsafe_allow_html=True)
    sc1, sc2, sc3, sc4 = st.columns([1.2, 1.2, 1.2, 1.4])
    with sc1:
        if st.button("📡 Simulate Normal Reading", use_container_width=True):
            p_st, _ = record_telemetry_and_evaluate(
                round(random.uniform(55.0, 72.0), 1),
                round(random.uniform(26.5, 30.0), 1),
                round(random.uniform(65.0, 78.0), 1),
                round(random.uniform(6.5, 7.0), 1),
                max(25.0, round(wl - 0.5, 1))
            )
            st.toast(f"ESP32 packet received! Pump: {p_st}")
            st.rerun()
    with sc2:
        if st.button("🏜️ Simulate Dry Soil (<40%)", use_container_width=True):
            p_st, _ = record_telemetry_and_evaluate(
                round(random.uniform(26.0, 36.0), 1),
                round(random.uniform(31.0, 35.0), 1),
                round(random.uniform(48.0, 58.0), 1),
                6.6,
                max(25.0, round(wl - 1.0, 1))
            )
            st.toast(f"Dry soil detected! Auto-irrigation triggered: Pump {p_st}")
            st.rerun()
    with sc3:
        if st.button("🚿 Irrigate & Restore Moisture", use_container_width=True):
            record_telemetry_and_evaluate(68.0, 28.0, 72.0, 6.8, max(20.0, round(wl - 2.0, 1)))
            st.toast("Irrigation completed. Soil moisture restored to 68%.")
            st.rerun()
    with sc4:
        toggle_label = "⏹️ Turn Water Pump OFF" if pump_state == "ON" else "▶️ Turn Water Pump ON"
        if st.button(toggle_label, use_container_width=True):
            new_state = "OFF" if pump_state == "ON" else "ON"
            db = get_conn()
            now = datetime.now()
            db.execute("""
                INSERT INTO irrigation_control (reading_id, moisture_threshold, pump_status, activation_reason, irrigation_date, irrigation_time)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (latest["reading_id"], settings["moisture_min"], new_state, f"Manual override by {user_name}", now.strftime("%Y-%m-%d"), now.strftime("%I:%M %p")))
            db.commit()
            db.close()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# PAGE 2: SENSOR DATA PAGE (Fig 4.5.3)
# ==============================================================================
def render_sensors():
    st.markdown("""
    <h1 class="page-heading">Sensor Data</h1>
    <p class="page-sub">Real-time data from your farm sensors (ESP32 + Soil Moisture + DHT22 + Water Level).</p><br>
    """, unsafe_allow_html=True)

    filter_choice = st.radio("Sensor Filter", ["All Sensors", "Soil Moisture", "Temperature", "Humidity", "Soil pH & Water Tank"], horizontal=True)

    db = get_conn()
    hist_rows = db.execute("SELECT * FROM sensor_readings ORDER BY reading_id DESC LIMIT 10").fetchall()
    db.close()
    hist_df = pd.DataFrame([dict(r) for r in reversed(hist_rows)])

    last_ts = f"{latest['reading_date']} {latest['reading_time']}"

    c1, c2 = st.columns(2)
    if filter_choice in ["All Sensors", "Soil Moisture"]:
        with c1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#dcfce7; color:#15803d;">🌱</div>
                    <span class="kpi-label">Soil Moisture Sensor</span>
                </div>
                <div class="kpi-value">{latest['soil_moisture']:.0f}%</div>
                <span class="badge-optimal">💧 Optimal</span>
                <p style="font-size:12px; color:#64748b; margin-top:10px;">Last updated: {last_ts}</p>
            </div>
            """, unsafe_allow_html=True)
            st.line_chart(hist_df.set_index("reading_id")[["soil_moisture"]], color="#198754", height=130)

    if filter_choice in ["All Sensors", "Temperature"]:
        with c2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#dbeafe; color:#1d4ed8;">🌡️</div>
                    <span class="kpi-label">Temperature Sensor (DHT22)</span>
                </div>
                <div class="kpi-value">{latest['temperature']:.0f}°C</div>
                <span class="badge-normal">🌡️ Normal</span>
                <p style="font-size:12px; color:#64748b; margin-top:10px;">Last updated: {last_ts}</p>
            </div>
            """, unsafe_allow_html=True)
            st.line_chart(hist_df.set_index("reading_id")[["temperature"]], color="#2563eb", height=130)

    c3, c4 = st.columns(2)
    if filter_choice in ["All Sensors", "Humidity"]:
        with c3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#e0f2fe; color:#0284c7;">💧</div>
                    <span class="kpi-label">Humidity Sensor (DHT22)</span>
                </div>
                <div class="kpi-value">{latest['humidity']:.0f}%</div>
                <span class="badge-normal">💧 Normal</span>
                <p style="font-size:12px; color:#64748b; margin-top:10px;">Last updated: {last_ts}</p>
            </div>
            """, unsafe_allow_html=True)
            st.line_chart(hist_df.set_index("reading_id")[["humidity"]], color="#0284c7", height=130)

    if filter_choice in ["All Sensors", "Soil pH & Water Tank"]:
        with c4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#dcfce7; color:#15803d;">🧪</div>
                    <span class="kpi-label">Soil pH & Reservoir Water Level</span>
                </div>
                <div class="kpi-value">pH {latest['soil_ph']:.1f} &nbsp;|&nbsp; Tank {latest['water_level']:.0f}%</div>
                <span class="badge-optimal">✅ Optimal</span>
                <p style="font-size:12px; color:#64748b; margin-top:10px;">Last updated: {last_ts}</p>
            </div>
            """, unsafe_allow_html=True)
            st.line_chart(hist_df.set_index("reading_id")[["water_level"]], color="#16a34a", height=130)

    # Custom Sensor Packet Submission (Simulating ESP32 HTTP POST)
    with st.expander("➕ Send Custom ESP32 Sensor Packet"):
        with st.form("custom_sensor_form"):
            f1, f2, f3, f4, f5 = st.columns(5)
            in_sm = f1.number_input("Soil Moisture (%)", 0.0, 100.0, float(latest["soil_moisture"]))
            in_tp = f2.number_input("Temperature (°C)", -10.0, 60.0, float(latest["temperature"]))
            in_hm = f3.number_input("Humidity (%)", 0.0, 100.0, float(latest["humidity"]))
            in_ph = f4.number_input("Soil pH", 3.0, 10.0, float(latest["soil_ph"]))
            in_wl = f5.number_input("Water Tank (%)", 0.0, 100.0, float(latest["water_level"]))
            if st.form_submit_button("Transmit Reading to IoT Cloud"):
                p_st, rsn = record_telemetry_and_evaluate(in_sm, in_tp, in_hm, in_ph, in_wl)
                st.success(f"Packet logged! Pump Status: **{p_st}** ({rsn})")
                st.rerun()


# ==============================================================================
# PAGE 3: REPORTS PAGE (Table 3.1 Sensor_Readings & Table 3.2 Irrigation_Control)
# ==============================================================================
def render_reports():
    st.markdown("""
    <h1 class="page-heading">Farm Reports & Historical Logs</h1>
    <p class="page-sub">Structured relational records from Sensor_Readings and Irrigation_Control tables.</p><br>
    """, unsafe_allow_html=True)

    db = get_conn()
    s_rows = db.execute("SELECT * FROM sensor_readings ORDER BY reading_id DESC").fetchall()
    i_rows = db.execute("SELECT * FROM irrigation_control ORDER BY irrigation_id DESC").fetchall()
    db.close()

    t1, t2 = st.tabs(["📊 Sensor_Readings Table", "🚰 Irrigation_Control Table"])
    with t1:
        df_s = pd.DataFrame([dict(r) for r in s_rows])
        st.dataframe(df_s, use_container_width=True)
        st.download_button("⬇️ Export Sensor Readings (CSV)", df_s.to_csv(index=False), "sensor_readings_report.csv", "text/csv")

    with t2:
        df_i = pd.DataFrame([dict(r) for r in i_rows])
        st.dataframe(df_i, use_container_width=True)
        st.download_button("⬇️ Export Irrigation Logs (CSV)", df_i.to_csv(index=False), "irrigation_control_report.csv", "text/csv")


# ==============================================================================
# PAGE 4: ALERTS & NOTIFICATIONS PAGE (Fig 4.5.4)
# ==============================================================================
def render_alerts():
    st.markdown("""
    <h1 class="page-heading">Alerts & Notifications</h1>
    <p class="page-sub">Stay informed about your farm's condition and important updates.</p><br>
    """, unsafe_allow_html=True)

    db = get_conn()
    alerts = db.execute("SELECT * FROM alerts ORDER BY alert_id DESC LIMIT 20").fetchall()
    db.close()

    sev_styles = {
        "High": ("#fee2e2", "#dc2626", "❗", "badge-danger"),
        "Medium": ("#fef3c7", "#d97706", "⚠️", "badge-warn"),
        "Info": ("#dbeafe", "#2563eb", "ℹ️", "badge-normal"),
        "Low": ("#dcfce7", "#16a34a", "🌱", "badge-optimal"),
    }

    for a in alerts:
        bg, fg, icon, badge_cls = sev_styles.get(a["severity"], ("#e2e8f0", "#334155", "🔔", "badge-normal"))
        st.markdown(f"""
        <div class="alert-row">
            <div class="alert-left">
                <div class="alert-circle" style="background:{bg}; color:{fg};">{icon}</div>
                <div>
                    <div style="font-size:15px; font-weight:700; color:#0f172a;">{a['title']}</div>
                    <div style="font-size:13px; color:#475569;">{a['description']}</div>
                </div>
            </div>
            <div style="text-align:right;">
                <span style="font-size:12px; color:#64748b; margin-right:10px;">{a['created_at']}</span>
                <span class="{badge_cls}">{a['severity']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================================
# PAGE 5: SETTINGS PAGE (Table 3.4: System_Settings)
# ==============================================================================
def render_settings():
    st.markdown("""
    <h1 class="page-heading">System Thresholds & Settings</h1>
    <p class="page-sub">Configure automated irrigation thresholds and ESP32 sampling intervals.</p><br>
    """, unsafe_allow_html=True)

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    with st.form("settings_form"):
        c1, c2 = st.columns(2)
        m_min = c1.number_input("Minimum Soil Moisture Threshold (%)", 10.0, 60.0, float(settings["moisture_min"]))
        m_max = c2.number_input("Maximum Soil Moisture Threshold (%)", 50.0, 95.0, float(settings["moisture_max"]))
        c3, c4 = st.columns(2)
        w_min = c3.number_input("Minimum Safe Reservoir Water Level (%)", 5.0, 50.0, float(settings["water_level_min"]))
        s_int = c4.number_input("ESP32 Sampling Interval (seconds)", 5, 3600, int(settings["sampling_interval"]))
        auto_irr = st.checkbox("Enable Automated Relay Irrigation Control", value=bool(settings["auto_irrigation"]))

        if st.form_submit_button("Save System Settings"):
            db = get_conn()
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            db.execute("""
                UPDATE system_settings
                SET moisture_min = ?, moisture_max = ?, water_level_min = ?, sampling_interval = ?, auto_irrigation = ?, updated_at = ?
                WHERE setting_id = ?
            """, (m_min, m_max, w_min, int(s_int), 1 if auto_irr else 0, now_str, settings["setting_id"]))
            db.commit()
            db.close()
            st.success("System settings updated!")
            st.rerun()
    st.caption(f"Last updated: {settings['updated_at']}")
    st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# ROUTER
# ==============================================================================
page = st.session_state.nav_page
if page == "Dashboard":
    render_dashboard()
elif page == "Sensors":
    render_sensors()
elif page == "Reports":
    render_reports()
elif page == "Alerts":
    render_alerts()
elif page == "Settings":
    render_settings()
