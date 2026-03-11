from firebase.firebase_config import db
from datetime import datetime

db.collection("waste_reports").add({
    "user_id": "test_user",
    "waste_type": "plastic",
    "disposal_status": "pending",
    "reward_points": 10,
    "timestamp": datetime.now()
})

print("Data successfully added to Firebase!")