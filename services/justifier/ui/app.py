import streamlit as st
import requests

API_URL = "http://api:8000/explain"

st.title("Suicide Risk Explanation System")

text = st.text_area("Input text")

if st.button("Run"):
    r = requests.post(API_URL, params={"text": text})
    r.raise_for_status()
    data = r.json()

    st.subheader("Explanation")
    st.markdown(data["explanation"])

    st.subheader("Timings (s)")
    st.json(data["timings_s"])
