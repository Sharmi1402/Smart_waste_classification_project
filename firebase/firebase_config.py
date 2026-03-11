import firebase_admin
from firebase_admin import credentials, firestore

# Load the service account key
cred = credentials.Certificate("firebase/serviceAccountKey.json")

# Initialize Firebase
firebase_admin.initialize_app(cred)

# Create Firestore database client
db = firestore.client()