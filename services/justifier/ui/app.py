import streamlit as st
import requests

API_URL = "http://api:8000/explain"

st.title("Suicide Risk Triage")

text = st.text_area("Post")


def evidence(title: str, points: list[dict]) -> None:
    st.markdown(f"**{title}**")
    if not points:
        st.markdown("- none")
    for item in points:
        st.markdown(f"- {item.get('point', '')} *({item.get('source', '?')})*")


if st.button("Run"):
    r = requests.post(API_URL, json={"text": text})
    r.raise_for_status()
    data = r.json()

    review = data["review"]
    if review["flag"]:
        st.error("Review first: " + "; ".join(review["reasons"]))
    else:
        st.success("No review flag")

    classifier = data["classifier"]
    opinion = data["second_opinion"]
    left, right = st.columns(2)
    left.metric("Classifier", classifier["label"], f"confidence {classifier['confidence']}",
                delta_color="off")
    right.metric("Second opinion", opinion["label"] if opinion else "unreadable")

    if opinion:
        st.markdown(f"**Summary:** {opinion.get('summary', '')}")
        evidence("Signs of risk", opinion.get("signs_of_risk", []))
        evidence("Signs against risk", opinion.get("signs_against_risk", []))
    else:
        st.warning("The LLM's answer is not valid JSON:")
        st.code(data["raw_response"])

    with st.expander("Timings (s)"):
        st.json(data["timings_s"])
