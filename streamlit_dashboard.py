# streamlit_dashboard.py
import streamlit as st
import sqlite3
import pandas as pd
import requests
import time
import matplotlib.pyplot as plt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ================= EMAIL CONFIG =================
EMAIL_SENDER = "pramodssdvg2@gmail.com"
EMAIL_PASSWORD = "xldf gitz cajl xoyv"
EMAIL_RECEIVER = "varunjavali07@gmail.com"

def send_email(subject, message):
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_SENDER
        msg["To"] = EMAIL_RECEIVER
        msg["Subject"] = subject

        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        st.error(f"Email failed: {e}")

# ================= APP =================
DB = "honeypot_logs.db"
st.set_page_config(page_title="Honeypot Dashboard", layout="wide")

# ---------------- LOGIN ----------------
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.markdown("## 🔐 Honeypot Dashboard Login")
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        if u == "admin" and p == "admin123":
            st.session_state.login = True
        else:
            st.error("Invalid credentials")
    st.stop()

# ---------------- DASHBOARD ----------------
st.title("🛡️ Honeypot Security Dashboard")

conn = sqlite3.connect(DB)

# ---------------- ATTACK SIMULATION ----------------
st.subheader("🚨 Trigger Attacks (UI Controlled)")

c1, c2, c3 = st.columns(3)

if c1.button("Attack /admin"):
    requests.get("http://localhost:8080/admin")
    send_email(
        "🚨 Honeypot Alert: /admin Access",
        "An attacker attempted to access /admin endpoint."
    )
    st.warning("Admin attack triggered & email sent")

if c2.button("Attack /login"):
    requests.get("http://localhost:8080/login")
    st.info("Login page accessed")

if c3.button("Bruteforce Login"):
    requests.post(
        "http://localhost:8080/login",
        data={"username": "admin", "password": "123456"}
    )
    send_email(
        "🚨 Honeypot Alert: Credential Attempt",
        "Bruteforce login attempt detected.\nUsername: admin\nPassword: 123456"
    )
    st.error("Bruteforce attack triggered & email sent")

st.divider()

# ---------------- LOAD DATA ----------------
req_df = pd.read_sql("SELECT * FROM requests", conn)
cred_df = pd.read_sql("SELECT * FROM credentials", conn)

# ---------------- TABLES ----------------
st.subheader("📄 Recent Requests")
st.dataframe(req_df.tail(20), use_container_width=True)

st.subheader("🔑 Captured Credentials")
st.dataframe(cred_df.tail(20), use_container_width=True)

# ---------------- GRAPHS ----------------
st.subheader("📊 Attack Analytics")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Top Attacked Paths")
    if not req_df.empty:
        fig, ax = plt.subplots()
        req_df["path"].value_counts().plot(kind="bar", ax=ax)
        ax.set_ylabel("Count")
        ax.set_xlabel("Path")
        st.pyplot(fig)

with col2:
    st.markdown("### Attack Timeline")
    if not req_df.empty:
        req_df["timestamp"] = pd.to_datetime(req_df["timestamp"])
        timeline = req_df.groupby(req_df["timestamp"].dt.minute).size()
        fig2, ax2 = plt.subplots()
        timeline.plot(ax=ax2)
        ax2.set_ylabel("Requests")
        ax2.set_xlabel("Minute")
        st.pyplot(fig2)

st.caption("⏱️ Auto refresh every 5 seconds")
time.sleep(5)
st.rerun()
