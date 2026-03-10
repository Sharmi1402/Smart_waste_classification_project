from ultralytics import YOLO
import cv2

# Load trained model
model = YOLO("model/best.pt")

# Test image
image_path = "test_images/wastetoday.jpg"

# Run prediction
results = model(image_path, conf=0.5)

# Show results
for result in results:
    boxes = result.boxes
    for box in boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        label = model.names[cls]

        print(f"Detected: {label} | Confidence: {conf:.2f}")

# Display image with bounding boxes
img = results[0].plot()

cv2.imshow("Waste Detection", img)
cv2.waitKey(0)
cv2.destroyAllWindows()