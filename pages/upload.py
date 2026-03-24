import streamlit as st
from detect import detect_waste
from firebase.firebase_config import db
from datetime import datetime
from streamlit_geolocation import streamlit_geolocation

# -------- PAGE CONFIG --------
st.set_page_config(
    page_title="Smart Waste Management",
    layout="wide"
)

# -------- DEBUG --------
st.write("SESSION DEBUG:", st.session_state)

# -------- UI STYLE --------
st.markdown("""
    <style>
    .stButton>button {
        background-color: #2E8B57;
        color: white;
        border-radius: 8px;
        height: 3em;
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# -------- AUTH CHECK --------
role = st.session_state.get("role")

if role != "user":
    st.error("Unauthorized access")
    st.stop()

st.header("Upload Waste Image")

# -------- LOCATION --------
st.subheader("📍 Detecting Your Location...")

location = streamlit_geolocation()

lat, lon = None, None

if location and location.get("latitude") is not None:
    lat = float(location["latitude"])
    lon = float(location["longitude"])
    st.success(f"Location detected: {lat:.5f}, {lon:.5f}")
else:
    st.warning("Please allow location access")

# -------- FILE UPLOAD --------
uploaded_file = st.file_uploader(
    "Upload Waste Image",
    type=["jpg", "jpeg", "png"]
)

# -------- MAIN --------
if uploaded_file:

    with open("temp.jpg", "wb") as f:
        f.write(uploaded_file.read())

    st.image("temp.jpg", caption="Uploaded Image")

    # -------- DETECTION --------
    detections = detect_waste("temp.jpg")

    bio_count = 0
    nonbio_count = 0

    if detections:
        for item in detections:
            label = item["label"]

            if label in ["BIODEGRADABLE", "PAPER", "CARDBOARD"]:
                bio_count += 1
            else:
                nonbio_count += 1

        total_objects = bio_count + nonbio_count

        if total_objects > 0:
            bio_percent = (bio_count / total_objects) * 100
            nonbio_percent = (nonbio_count / total_objects) * 100
        else:
            bio_percent = 0
            nonbio_percent = 0

        st.subheader("Final Waste Classification")

        col1, col2 = st.columns(2)
        col1.metric("Biodegradable", f"{bio_percent:.0f}%")
        col2.metric("Non-Biodegradable", f"{nonbio_percent:.0f}%")

        waste_type = "BIODEGRADABLE" if bio_percent >= nonbio_percent else "NON-BIODEGRADABLE"

        st.success(f"Final Waste Type: {waste_type}")

    else:
        st.warning("No waste detected")
        waste_type = "UNKNOWN"
        bio_count = 0
        nonbio_count = 0
        total_objects = 0

    # -------- STATUS --------
    status = st.selectbox(
        "Waste Disposal Status",
        ["Pending", "Disposed"]
    )

    # -------- SUBMIT --------
    if st.button("Submit Report"):

        # 🎯 REWARD SYSTEM
        points_from_detection = total_objects * 2
        points_from_type = (bio_count * 2) + (nonbio_count * 3)
        admin_bonus = 10 if status == "Disposed" else 0

        reward_points = points_from_detection + points_from_type + admin_bonus

        # 💾 SAVE
        report = {
            "user_id": st.session_state["user_id"],
            "waste_type": waste_type,
            "bio_count": bio_count,
            "nonbio_count": nonbio_count,
            "total_objects": total_objects,
            "reward_points": reward_points,
            "disposal_status": status,
            "location": {
                "latitude": lat,
                "longitude": lon
            } if lat is not None and lon is not None else None,
            "timestamp": datetime.now()
        }

        db.collection("waste_reports").add(report)

        # 🔄 UPDATE USER POINTS
        user_ref = db.collection("users").document(st.session_state["user_id"])
        user_doc = user_ref.get()

        if user_doc.exists:
            current_points = user_doc.to_dict().get("points", 0)

            user_ref.update({
                "points": current_points + reward_points
            })

        st.success("Report submitted successfully!")
        st.metric("Points Earned", reward_points)