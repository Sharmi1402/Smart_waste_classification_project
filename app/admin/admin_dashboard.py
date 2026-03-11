import streamlit as st
import sys
import os
import pandas as pd
import plotly.express as px

# Fix import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from firebase.firebase_config import db

# Page settings
st.set_page_config(page_title="Smart Waste Admin", layout="wide")

# Sidebar
st.sidebar.title("Admin Panel")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard Overview", "Waste Reports", "Rewards"]
)

# Fetch Firebase data
docs = db.collection("waste_reports").stream()
data = [doc.to_dict() for doc in docs]
df = pd.DataFrame(data)

if df.empty:
    st.warning("No data available")
    st.stop()

# ---------------- DASHBOARD ----------------

if page == "Dashboard Overview":

    st.title("♻ Smart Waste Management Dashboard")

    total_reports = len(df)
    bio = (df["waste_type"] == "BIODEGRADABLE").sum()
    nonbio = (df["waste_type"] == "NON-BIODEGRADABLE").sum()
    pending = (df["disposal_status"] == "Pending").sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reports", total_reports)
    col2.metric("Biodegradable Waste", bio)
    col3.metric("Non-Biodegradable Waste", nonbio)
    col4.metric("Pending Disposal", pending)

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Waste Type Distribution")
        fig = px.pie(df, names="waste_type")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Disposal Status")
        fig2 = px.bar(df["disposal_status"].value_counts())
        st.plotly_chart(fig2, use_container_width=True)

# ---------------- REPORTS ----------------

elif page == "Waste Reports":

    st.title("📋 Waste Reports")

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Pending", "Disposed"]
    )

    if status_filter != "All":
        filtered = df[df["disposal_status"] == status_filter]
    else:
        filtered = df

    st.dataframe(filtered, use_container_width=True)

# ---------------- REWARD SYSTEM ----------------

elif page == "Rewards":

    st.title("🏆 Reward Management")

    user = st.text_input("User ID")
    points = st.number_input("Reward Points", min_value=0)

    if st.button("Update Reward"):

        docs = db.collection("waste_reports").where("user_id", "==", user).stream()

        for doc in docs:
            db.collection("waste_reports").document(doc.id).update({
                "reward_points": points
            })

        st.success("Reward updated successfully")