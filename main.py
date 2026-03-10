from ultralytics import YOLO

model = YOLO("model/best.pt")

results = model("dataset/images/test/plastic1131_jpg.rf.2038396af8062ce13116f81e41c612ae.jpg" ,conf=0.5)

for r in results:
    boxes = r.boxes
    for box in boxes:
        class_id = int(box.cls[0])
        confidence = float(box.conf[0])
        class_name = model.names[class_id]

        print(f"Detected: {class_name} | Confidence: {confidence:.2f}")
        print(model.names)