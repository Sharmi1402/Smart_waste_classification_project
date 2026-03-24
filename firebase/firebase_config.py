import pyrebase
import firebase_admin
from firebase_admin import credentials, firestore

# -------- PYREBASE CONFIG (AUTH) --------
firebase_config = {
    "apiKey": "AIzaSyDV6kncjYeAAxjVraE4RdLCNA-tPHeNzKk",  
    "authDomain": "smart-waste-management-9ab01.firebaseapp.com",
    "projectId": "smart-waste-management-9ab01",
    "storageBucket": "smart-waste-management-9ab01.firebasestorage.app",
    "messagingSenderId": "692138431100",
    "appId": "1:692138431100:web:f7ffae29c90431cb78eff9",
    "databaseURL": ""
}

firebase = pyrebase.initialize_app(firebase_config)
auth = firebase.auth()

# -------- FIREBASE ADMIN (FIRESTORE) --------
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase/serviceAccount.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()