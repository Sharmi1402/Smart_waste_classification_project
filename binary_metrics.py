from ultralytics import YOLO
from sklearn.metrics import classification_report
import os

model = YOLO("model/best.pt")

image_folder = "dataset/images/test"
label_folder = "dataset/labels/test"

bio_ids = [0,1,4]      # BIODEGRADABLE, CARDBOARD, PAPER
nonbio_ids = [2,3,5]   # GLASS, METAL, PLASTIC

true_labels = []
pred_labels = []

for img in os.listdir(image_folder):

    img_path = os.path.join(image_folder, img)
    label_path = os.path.join(label_folder, img.replace(".jpg",".txt"))

    # Read true class
    with open(label_path,"r") as f:
        line = f.readline().split()
        true_class = int(line[0])

    if true_class in bio_ids:
        true_labels.append("BIODEGRADABLE")
    else:
        true_labels.append("NON-BIODEGRADABLE")

    # Model prediction
    results = model(img_path)

    bio_count = 0
    nonbio_count = 0

    for box in results[0].boxes:

        cls = int(box.cls[0])

        if cls in bio_ids:
            bio_count += 1
        else:
            nonbio_count += 1

    if bio_count >= nonbio_count:
        pred_labels.append("BIODEGRADABLE")
    else:
        pred_labels.append("NON-BIODEGRADABLE")

print(classification_report(true_labels,pred_labels))