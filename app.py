import streamlit as st
from ultralytics import YOLO
from PIL import Image
import cv2
import numpy as np

# Load model
model = YOLO("model/best.pt")

st.title("Smart Waste Detection System")

uploaded_file = st.file_uploader("Upload Waste Image", type=["jpg","png","jpeg"])

if uploaded_file is not None:

    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image")

    img = np.array(image)

    results = model(img, conf=0.5)

    output = results[0].plot()

    st.image(output, caption="Detection Result")

    labels = []

    for box in results[0].boxes:
        cls = int(box.cls[0])
        label = model.names[cls]
        labels.append(label)

    st.write("Detected Waste:", labels)