import streamlit as st
from firebase.firebase_config import db
import pandas as pd
from streamlit_geolocation import streamlit_geolocation
from certificates.certificate_generator import generate_certificate
import geocoder

# -------- AUTH CHECK --------
if "role" not in st.session_state or st.session_state["role"] != "user":
    st.error("Unauthorized access")
    st.stop()

st.title("👤 User Dashboard")

# -------- GET USER DETAILS --------
user_ref = db.collection("users").document(st.session_state["user_id"])
user_doc = user_ref.get()

if user_doc.exists:
    user_data = user_doc.to_dict()
    user_name = user_data.get("name", "User")
    total_user_points = user_data.get("points", 0)
else:
    user_name = "User"
    total_user_points = 0

# Store in session_state for consistent access
st.session_state["user_name"] = user_name
st.session_state["total_user_points"] = total_user_points

# -------- SIDEBAR --------
st.sidebar.title("👤 User Panel")
st.sidebar.write(f"Welcome, {st.session_state['user_name']}")

st.sidebar.divider()
st.sidebar.markdown("### 👤 Account")

if st.sidebar.button("🚪 Logout"):
    st.session_state.clear()
    st.switch_page("pages/login.py")

# -------- USER GREETING --------
st.write(f"Welcome, **{st.session_state['user_name']}** 👋")

# -------- FETCH USER REPORTS --------
reports = db.collection("waste_reports") \
            .where("user_id", "==", st.session_state["user_id"]) \
            .stream()

data = []
for report in reports:
    r = report.to_dict()
    data.append({
        "Waste Type": r.get("waste_type"),
        "Status": r.get("disposal_status"),
        "Reward Points": r.get("reward_points"),
        "Timestamp": r.get("timestamp")
    })

df = pd.DataFrame(data)

# -------- METRICS --------
col1, col2 = st.columns(2)
col1.metric("Total Reports", len(df))
col2.metric("Total Points Earned", int(st.session_state["total_user_points"]))

st.divider()

# -------- LOCATION SECTION --------
st.subheader("📍 Your Location")
st.info("👉 System will try GPS → IP → Manual")

location = streamlit_geolocation()

# Initialize session
if "lat" not in st.session_state:
    st.session_state["lat"] = None
    st.session_state["lon"] = None

lat, lon = None, None

# METHOD 1: GPS
if location and location.get("latitude"):
    lat = float(location["latitude"])
    lon = float(location["longitude"])
    st.success(f"📍 Exact Location: {lat:.5f}, {lon:.5f}")

# METHOD 2: IP fallback
elif st.session_state["lat"] is None:
    st.warning("⚠️ GPS not available. Using approximate location...")
    g = geocoder.ip('me')
    if g.latlng:
        lat, lon = g.latlng
        st.success(f"📍 Approx Location: {lat:.5f}, {lon:.5f}")

# METHOD 3: Manual
if lat is None:
    st.warning("Enter your location manually 👇")
    lat = st.number_input("Latitude", format="%.6f")
    lon = st.number_input("Longitude", format="%.6f")
    if lat and lon:
        st.success(f"📍 Manual Location: {lat}, {lon}")

# Store in session
if lat and lon:
    st.session_state["lat"] = lat
    st.session_state["lon"] = lon

# MAP
if st.session_state["lat"] is not None and st.session_state["lon"] is not None:
    st.map(pd.DataFrame({
        "lat": [st.session_state["lat"]],
        "lon": [st.session_state["lon"]]
    }))

st.divider()

# -------- CERTIFICATE SECTION --------
st.subheader("🎖️ Your Certificate")
MIN_POINTS = 500

if st.session_state["total_user_points"] >= MIN_POINTS:
    st.success("🎉 You unlocked your certificate!")

    if st.button("Generate Certificate"):
        file_path = generate_certificate(
            st.session_state["user_name"],
            st.session_state["total_user_points"]
        )
        with open(file_path, "rb") as f:
            st.download_button(
                label="📄 Download Certificate",
                data=f,
                file_name=f"{st.session_state['user_name']}_certificate.pdf",
                mime="application/pdf"
            )
else:
    remaining = MIN_POINTS - st.session_state["total_user_points"]
    st.warning(f"Earn {remaining} more points to unlock certificate")

st.divider()

# -------- TABS --------
tab1, tab2 = st.tabs(["📤 Upload Waste", "📊 My Reports"])

with tab1:
    st.subheader("Upload Waste Image")
    if st.button("Go to Upload Page"):
        st.switch_page("pages/upload.py")

with tab2:
    st.subheader("My Reports")
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No reports found")