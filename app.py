import streamlit as st

st.set_page_config(page_title="Smart Waste Management System")

st.title("Smart Waste Management System")

st.write("Welcome to the Smart Waste Detection Platform")

if st.button("Login"):
    st.switch_page("pages/login.py")