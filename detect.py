from ultralytics import YOLO

# Load trained YOLO model
model = YOLO("model/best.pt")

def detect_waste(image_path):
    """
    Detect waste type from an image using YOLO model
    Returns list of detected labels
    """

    results = model(image_path)

    detected_labels = []

    for result in results:
        boxes = result.boxes

        if boxes is not None:
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                label = model.names[cls]

                detected_labels.append({
                    "label": label,
                    "confidence": round(conf, 2)
                })

    return detected_labels