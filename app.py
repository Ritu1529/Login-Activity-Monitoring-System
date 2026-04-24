import streamlit as st
import pandas as pd
import datetime
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
import socket
import platform
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Login Monitoring System",
    page_icon="🔐",
    layout="centered"
)

# ---------------- STYLING ----------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f172a, #1e293b);
}
.block-container {
    background-color: rgba(255, 255, 255, 0.05);
    padding: 2rem;
    border-radius: 12px;
}
h1, h2, h3 { color: #ffffff !important; }
p { color: #cbd5e1 !important; }
label { color: #e2e8f0 !important; }
input {
    background-color: #f1f5f9 !important;
    color: black !important;
    border-radius: 8px;
}
button[kind="primary"] {
    background-color: #38bdf8 !important;
    color: white !important;
    border-radius: 10px;
    font-weight: 600;
}
.risk-low    { color: #4ade80; font-weight: bold; font-size: 1.1rem; }
.risk-medium { color: #facc15; font-weight: bold; font-size: 1.1rem; }
.risk-high   { color: #f87171; font-weight: bold; font-size: 1.1rem; }
.info-box {
    background-color: rgba(255,255,255,0.07);
    border-radius: 10px;
    padding: 1rem 1.5rem;
    margin-bottom: 1rem;
    color: #e2e8f0;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------
st.markdown("## 🔐 Login Activity Monitoring System")
st.write("Real-time login monitoring system for detecting suspicious activity.")

# ---------------- SESSION STATE ----------------
for key, default in {
    "page": "login",
    "login_hour": None,
    "login_time": None,
    "prediction": None,
    "username": "",
    "anomaly_score": None,
    "session_start": None,
    "device_info": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---------------- HELPERS ----------------

CSV_PATH = "activity.csv"

def load_data():
    try:
        df = pd.read_csv(CSV_PATH)
        # Ensure required columns exist
        for col in ["User", "Login_Hour", "Login_Time", "Day_of_Week", "Login_Count", "IP_Address", "Device_Info"]:
            if col not in df.columns:
                if col in ["Login_Hour", "Day_of_Week", "Login_Count"]:
                    df[col] = 0
                else:
                    df[col] = ""
        return df
    except FileNotFoundError:
        return pd.DataFrame(columns=["User", "Login_Hour", "Login_Time", "Day_of_Week", "Login_Count", "IP_Address", "Device_Info"])

def get_device_info():
    """Collect available device/network info."""
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
    except Exception:
        hostname = "Unknown"
        ip = "127.0.0.1"

    os_info = f"{platform.system()} {platform.release()}"
    return {
        "ip": ip,
        "hostname": hostname,
        "os": os_info,
    }

def build_model(df):
    """Train IsolationForest on multi-feature data."""
    features = ["Login_Hour", "Day_of_Week", "Login_Count"]
    X = df[features].fillna(0)
    if len(X) < 5:
        # Not enough data — return a dummy model
        model = IsolationForest(contamination=0.2, random_state=42)
        model.fit(X if len(X) > 0 else pd.DataFrame([[12, 1, 1]], columns=features))
        return model
    model = IsolationForest(contamination=0.2, random_state=42)
    model.fit(X)
    return model

def get_risk_label(score):
    """Convert anomaly score to risk level."""
    if score >= 0.0:
        return "Low", "risk-low", "✅"
    elif score >= -0.1:
        return "Medium", "risk-medium", "⚠️"
    else:
        return "High", "risk-high", "🚨"

def session_timer_display():
    """Show elapsed session time."""
    if st.session_state.session_start:
        elapsed = int(time.time() - st.session_state.session_start)
        mins, secs = divmod(elapsed, 60)
        hrs, mins  = divmod(mins, 60)
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return "00:00:00"

# ================= LOGIN PAGE =================
if st.session_state.page == "login":

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.subheader("🔑 User Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        login_button = st.button("🔓 Login")

        if login_button:
            # ---- Validation ----
            if not username.strip():
                st.error("❌ Username cannot be empty.")
            elif not password.strip():
                st.error("❌ Password cannot be empty.")
            else:
                now          = datetime.datetime.now()
                login_hour   = now.hour
                login_time   = now.strftime("%d-%m-%Y %H:%M:%S")
                day_of_week  = now.weekday()          # 0=Mon … 6=Sun
                device_info  = get_device_info()

                # Load data & compute per-user login frequency
                data = load_data()
                user_count = int(data[data["User"] == username].shape[0]) + 1

                # Build model BEFORE adding new row
                model = build_model(data)

                # Predict on new login
                score      = model.decision_function([[login_hour, day_of_week, user_count]])[0]
                prediction = model.predict([[login_hour, day_of_week, user_count]])[0]

                # Append new entry ONCE
                new_entry = pd.DataFrame([{
                    "User":        username,
                    "Login_Hour":  login_hour,
                    "Login_Time":  login_time,
                    "Day_of_Week": day_of_week,
                    "Login_Count": user_count,
                    "IP_Address":  device_info["ip"],
                    "Device_Info": f"{device_info['os']} | {device_info['hostname']}",
                }])
                data = pd.concat([data, new_entry], ignore_index=True)
                data.to_csv(CSV_PATH, index=False)

                # Save to session state
                st.session_state.login_hour    = login_hour
                st.session_state.login_time    = login_time
                st.session_state.prediction    = prediction
                st.session_state.username      = username
                st.session_state.anomaly_score = score
                st.session_state.session_start = time.time()
                st.session_state.device_info   = device_info
                st.session_state.page          = "dashboard"
                st.rerun()

# ================= DASHBOARD PAGE =================
if st.session_state.page == "dashboard":

    # ---- Header row ----
    col_title, col_logout = st.columns([3, 1])
    with col_title:
        st.markdown("## 📊 Dashboard")
    with col_logout:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("⬅ Logout"):
            for key in ["login_hour","login_time","prediction","username","anomaly_score","session_start","device_info"]:
                st.session_state[key] = None if key != "device_info" else {}
            st.session_state.username = ""
            st.session_state.page = "login"
            st.rerun()

    # ---- Session info bar ----
    st.markdown(
        f'<div class="info-box">👤 <b>{st.session_state.username}</b> &nbsp;|&nbsp; '
        f'🕒 Login: {st.session_state.login_time} &nbsp;|&nbsp; '
        f'⏱ Session: {session_timer_display()}</div>',
        unsafe_allow_html=True
    )

    # ---- Anomaly alert ----
    score      = st.session_state.anomaly_score
    prediction = st.session_state.prediction
    risk, css_class, icon = get_risk_label(score)

    if prediction == -1:
        st.error(f"🚨 Suspicious login detected!  Risk Level: **{risk}**  (Score: {score:.4f})")
    else:
        st.success(f"✅ Login behaviour appears normal.  Risk Level: **{risk}**  (Score: {score:.4f})")

    # ---- Device / IP info ----
    dev = st.session_state.device_info
    with st.expander("🖥️ Device & Network Info"):
        col1, col2, col3 = st.columns(3)
        col1.metric("IP Address",  dev.get("ip", "N/A"))
        col2.metric("Hostname",    dev.get("hostname", "N/A"))
        col3.metric("OS",          dev.get("os", "N/A"))

    st.markdown("---")

    # ---- Load fresh data ----
    data = load_data()

    # ---- Summary ----
    st.subheader("📊 System Summary")

    # Rebuild model for accurate anomaly counts
    model = build_model(data)
    features = ["Login_Hour", "Day_of_Week", "Login_Count"]
    if len(data) > 0:
        preds = model.predict(data[features].fillna(0))
        total      = len(data)
        suspicious = int(sum(preds == -1))
        normal     = total - suspicious
    else:
        total = suspicious = normal = 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Logins",      total)
    c2.metric("Normal Logins",     normal)
    c3.metric("Suspicious Logins", suspicious)

    st.markdown("---")

    # ---- Login History Table ----
    st.subheader("📋 Login History")

    if len(data) > 0:
        display_df = data.copy()
        display_df.index = range(1, len(display_df) + 1)

        # Add risk column using model scores
        if len(data) >= 1:
            scores = model.decision_function(data[features].fillna(0))
            labels = model.predict(data[features].fillna(0))
            display_df["Risk"]   = ["High" if l == -1 else "Low" for l in labels]
            display_df["Score"]  = [f"{s:.4f}" for s in scores]

        show_cols = [c for c in ["User","Login_Hour","Login_Time","IP_Address","Device_Info","Risk","Score"]
                     if c in display_df.columns]
        st.dataframe(display_df[show_cols], use_container_width=True)
    else:
        st.info("No login history yet.")

    st.markdown("---")

    # ---- Graph ----
    st.subheader("📈 Login Activity Graph")

    if len(data) > 0:
        data["Index"] = range(len(data))

        if len(data) >= 1:
            pred_labels = model.predict(data[features].fillna(0))
            data["Pred"] = pred_labels

        normal_data  = data[data["Pred"] == 1]  if "Pred" in data.columns else data
        anomaly_data = data[data["Pred"] == -1] if "Pred" in data.columns else pd.DataFrame()

        fig, ax = plt.subplots(figsize=(10, 5))
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")

        ax.plot(data["Index"], data["Login_Hour"],
                color="cyan", linewidth=2, label="Login Activity")

        if len(anomaly_data) > 0:
            ax.scatter(anomaly_data["Index"], anomaly_data["Login_Hour"],
                       color="red", s=200, zorder=5, label="Anomaly")

        ax.set_title("User Login Behaviour", color="white")
        ax.set_xlabel("Login Attempt", color="white")
        ax.set_ylabel("Login Hour", color="white")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white")
        ax.yaxis.label.set_color("white")
        legend = ax.legend(facecolor="#1e293b", labelcolor="white")
        ax.grid(color="#334155", linestyle="--", alpha=0.5)

        st.pyplot(fig)
    else:
        st.info("No data to plot yet.")

    st.markdown("---")
    st.caption("🔄 Refresh the page to update session timer.")
