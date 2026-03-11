import streamlit as st
from detect import detect_waste
from firebase.firebase_config import db
from datetime import datetime

st.title("Smart Waste Detection System")

# Upload image
uploaded_file = st.file_uploader("Upload Waste Image", type=["jpg","png","jpeg"])

if uploaded_file:

    # Save uploaded image temporarily
    with open("temp.jpg","wb") as f:
        f.write(uploaded_file.read())

    st.image("temp.jpg", caption="Uploaded Image")

    # Run detection
    detections = detect_waste("temp.jpg")

    if detections:

        st.subheader("Detection Results")

        for item in detections:
            st.write(f"{item['label']} (Confidence: {item['confidence']})")

        waste_type = detections[0]["label"]

    else:
        st.write("No waste detected")
        waste_type = "unknown"

    # User selects disposal status
    status = st.selectbox(
        "Waste Disposal Status",
        ["Not Disposed", "Disposed"]
    )

    # Submit button
    if st.button("Submit Report"):

        db.collection("waste_reports").add({

            "user_id": "user1",
            "waste_type": waste_type,
            "disposal_status": status,
            "reward_points": 10,
            "timestamp": datetime.now()

        })

        st.success("Waste report submitted successfully!")