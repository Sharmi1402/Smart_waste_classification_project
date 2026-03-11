import streamlit as st
from ultralytics import YOLO
from PIL import Image
import cv2
import numpy as np
from datetime import datetime
from firebase.firebase_config import db

# Load trained YOLO model
model = YOLO("model/best.pt")

st.title("Smart Waste Detection System")

uploaded_file = st.file_uploader("Upload Waste Image", type=["jpg","png","jpeg"])

if uploaded_file is not None:

    # Open image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image")

    # Convert image for YOLO
    img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    # Run detection
    results = model(img, conf=0.5)

    # Show detection image
    output = results[0].plot()
    st.image(output, caption="Detection Result")

    bio_count = 0
    nonbio_count = 0

    # Check detected classes
    for box in results[0].boxes:

        cls = int(box.cls[0])
        label = model.names[cls]

        if label in ["BIODEGRADABLE","PAPER","CARDBOARD"]:
            bio_count += 1
        else:
            nonbio_count += 1

    total = bio_count + nonbio_count

    if total > 0:
        bio_percent = (bio_count / total) * 100
        nonbio_percent = (nonbio_count / total) * 100
    else:
        bio_percent = 0
        nonbio_percent = 0

    # Show percentages in Streamlit
    st.subheader("Waste Classification Result")

    st.write(f"Biodegradable : {bio_percent:.0f}%")
    st.write(f"Non-Biodegradable : {nonbio_percent:.0f}%")

    # Decide final waste type
    if bio_percent >= nonbio_percent:
        waste_type = "BIODEGRADABLE"
    else:
        waste_type = "NON-BIODEGRADABLE"

    # Disposal status selection
    status = st.selectbox(
        "Waste Disposal Status",
        ["Pending","Disposed"]
    )

    # Submit report button
    if st.button("Submit Report"):

        db.collection("waste_reports").add({
            "user_id": "test_user",
            "waste_type": waste_type,
            "biodegradable_percent": int(bio_percent),
            "non_biodegradable_percent": int(nonbio_percent),
            "disposal_status": status,
            "reward_points": 10,
            "timestamp": datetime.now()
        })

        st.success("Report submitted successfully!")