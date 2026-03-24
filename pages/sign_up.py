import streamlit as st
from firebase.firebase_config import auth, db
from datetime import datetime

st.set_page_config(page_title="Signup", layout="centered")

st.title("📝 Sign Up")

# -------- INPUT FIELDS --------
name = st.text_input("Full Name")
email = st.text_input("Email")
password = st.text_input("Password", type="password")
phone = st.text_input("Phone Number")

# -------- SIGNUP BUTTON --------
if st.button("Create Account"):

    if name and email and password:

        try:
            # -------- CREATE USER IN FIREBASE AUTH --------
            user = auth.create_user_with_email_and_password(email, password)
            user_id = user["localId"]

            # -------- STORE USER IN FIRESTORE --------
            db.collection("users").document(user_id).set({
                "name": name,
                "email": email,
                "phone": phone,
                "role": "user",   # ✅ FIXED (no admin from signup)
                "points": 0,
                "status": "active",
                "created_at": datetime.now(),
                "last_login": None,
                "location": {
                    "latitude": None,
                    "longitude": None
                }
            })

            st.success("✅ Account created successfully!")

            # -------- REDIRECT TO LOGIN --------
            st.switch_page("login")

        except Exception as e:
            st.error(f"Signup failed: {e}")

    else:
        st.warning("Please fill all required fields")

# -------- BACK TO LOGIN --------
st.divider()

if st.button("Back to Login"):
    st.switch_page("pages/login.py")