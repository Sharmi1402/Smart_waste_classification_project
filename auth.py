import firebase_admin
from firebase_admin import credentials, auth

# ✅ PREVENT MULTIPLE INIT
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase/ServiceAccount.json")
    firebase_admin.initialize_app(cred)

def signup_user(email, password):
    user = auth.create_user(
        email=email,
        password=password
    )
    return user.uid

def login_user(email):
    try:
        user = auth.get_user_by_email(email)
        return user.uid
    except:
        return None