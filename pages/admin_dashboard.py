import streamlit as st
from firebase.firebase_config import db
import pandas as pd
import plotly.express as px

# -------- CONFIG --------
st.set_page_config(page_title="Admin Dashboard", layout="wide")

# -------- AUTH --------
if st.session_state.get("role") != "admin":
    st.error("Unauthorized access")
    st.stop()

# -------- SIDEBAR --------
st.sidebar.title("🛠 Admin Panel")
menu = st.sidebar.radio("Navigation", [
    "📊 Dashboard",
    "⚡ Action Center",
    "👤 Users",
    "📍 Map View",
    "🎖 Certificates"
])
# -------- LOGOUT --------
st.sidebar.divider()
st.sidebar.markdown("### 👤 Account")

if st.sidebar.button("🚪 Logout"):
    st.session_state.clear()
    st.switch_page("pages/login.py")  
st.title("🚀 Smart Waste Management")

# -------- FETCH REPORTS --------
reports = db.collection("waste_reports").stream()
data = []

for report in reports:
    r = report.to_dict()
    loc = r.get("location") or {}

    data.append({
        "Report ID": report.id,
        "User ID": r.get("user_id"),
        "Waste Type": r.get("waste_type", "Unknown"),
        "Status": r.get("disposal_status", "Pending"),
        "Points": r.get("reward_points", 0),
        "Latitude": loc.get("latitude"),
        "Longitude": loc.get("longitude"),
        "Timestamp": r.get("timestamp")
    })

df = pd.DataFrame(data)

# -------- FETCH USERS --------
users = db.collection("users").stream()
user_list = []

for u in users:
    d = u.to_dict()
    user_list.append({
        "User ID": u.id,
        "Name": d.get("name", "Unknown"),
        "Email": d.get("email", ""),
        "Points": d.get("points", 0)
    })

users_df = pd.DataFrame(user_list)

# ==============================
# 📊 DASHBOARD
# ==============================
if menu == "📊 Dashboard":

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reports", len(df))
    col2.metric("Pending Reports", len(df[df["Status"] == "Pending"]))
    col3.metric("Total Users", len(users_df))
    col4.metric("Total Points", int(df["Points"].sum()))

    st.divider()

    st.subheader("📊 Waste Distribution")
    fig = px.pie(df, names="Waste Type")
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("⚠️ Pending Reports (Need Action)")
    pending_df = df[df["Status"] == "Pending"]

    if not pending_df.empty:
        st.dataframe(pending_df, use_container_width=True)
    else:
        st.success("No pending reports 🎉")

# ==============================
# ⚡ ACTION CENTER (MAIN FEATURE)
# ==============================
elif menu == "⚡ Action Center":

    st.subheader("⚡ Review Pending Reports")

    pending_df = df[df["Status"] == "Pending"]

    if pending_df.empty:
        st.success("All reports processed 🎉")
    else:
        for i, row in pending_df.iterrows():

            with st.container():
                st.markdown(f"### 🧾 Report ID: {row['Report ID']}")
                st.write(f"👤 User: {row['User ID']}")
                st.write(f"♻️ Waste: {row['Waste Type']}")

                col1, col2 = st.columns(2)

                if col1.button(f"✅ Approve {row['Report ID']}"):
                    db.collection("waste_reports").document(row["Report ID"]).update({
                        "disposal_status": "Disposed",
                        "reward_points": 10
                    })

                    # Update user points
                    user_ref = db.collection("users").document(row["User ID"])
                    user_doc = user_ref.get()

                    if user_doc.exists:
                        current = user_doc.to_dict().get("points", 0)
                        user_ref.update({"points": current + 10})

                    st.success("Approved ✅")
                    st.rerun()

                if col2.button(f"❌ Reject {row['Report ID']}"):
                    db.collection("waste_reports").document(row["Report ID"]).update({
                        "disposal_status": "Rejected"
                    })
                    st.warning("Rejected ❌")
                    st.rerun()

                st.divider()

# ==============================
# 👤 USERS
# ==============================
elif menu == "👤 Users":

    st.subheader("👤 Users Overview")

    if not users_df.empty:
        st.dataframe(users_df, use_container_width=True)

        selected_user = st.selectbox("Select User", users_df["User ID"])

        user_reports = df[df["User ID"] == selected_user]

        st.subheader("📋 User Reports")
        st.dataframe(user_reports, use_container_width=True)

    else:
        st.warning("No users found")

# ==============================
# 📍 MAP VIEW
# ==============================
elif menu == "📍 Map View":

    st.subheader("📍 Waste Locations")

    map_df = df.dropna(subset=["Latitude", "Longitude"])

    if not map_df.empty:
        st.map(map_df.rename(columns={
            "Latitude": "lat",
            "Longitude": "lon"
        }))
    else:
        st.warning("No location data")

# ==============================
# 🎖 CERTIFICATES
# ==============================
elif menu == "🎖 Certificates":

    st.subheader("🎖 Eligible Users")

    eligible = users_df[users_df["Points"] >= 500]

    if not eligible.empty:
        st.dataframe(eligible, use_container_width=True)
    else:
        st.info("No users eligible yet")