import streamlit as st
from firebase.firebase_config import auth, db

# -------- PAGE CONFIG --------
st.set_page_config(
    page_title="Smart Waste Management",
    layout="wide"
)

# -------- STYLE --------
st.markdown("""
    <style>
    .stButton>button {
        background-color: #2E8B57;
        color: white;
        border-radius: 8px;
        height: 3em;
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🔐 Login")

email = st.text_input("Email")
password = st.text_input("Password", type="password")

# -------- LOGIN --------
if st.button("Login"):

    if not email or not password:
        st.warning("Please enter email and password")
        st.stop()

    try:
        # ✅ FIREBASE AUTH LOGIN
        user = auth.sign_in_with_email_and_password(email, password)
        uid = user["localId"]

        # ✅ FETCH USER FROM FIRESTORE
        user_doc = db.collection("users").document(uid).get()

        # 🔥 CREATE USER ONLY IF NOT EXISTS
        if not user_doc.exists:
            db.collection("users").document(uid).set({
                "email": email,
                "role": "user",
                "points": 0,
                "status": "active"
            })
            role = "user"
        else:
            user_data = user_doc.to_dict()
            role = user_data.get("role", "user")

        # 🔥 FORCE ADMIN (VERY IMPORTANT)
        if email == "admin_cleanTech@gmail.com":
            role = "admin"

        # ✅ SESSION
        st.session_state["user_id"] = uid
        st.session_state["role"] = role

        st.success("Login successful")

        # ✅ DEBUG (optional - remove later)
        # st.write("Logged in as:", role)

        # ✅ ROLE-BASED REDIRECT
        if role == "admin":
            st.switch_page("pages/admin_dashboard.py")
        else:
            st.switch_page("pages/user_dashboard.py")

        st.stop()

    except Exception as e:
        st.error(f"Login failed: {e}")

# -------- SIGNUP NAVIGATION --------
st.divider()

if st.button("Create New Account"):
    st.switch_page("pages/sign_up.py")