import streamlit as st

from config.settings import (
    DEFAULT_MODEL,
    ALTERNATIVE_MODEL
)


st.set_page_config(
    page_title="MeetInsight AI",
    page_icon="📝",
    layout="wide"
)


st.title("MeetInsight AI")

st.subheader(
    "Assistant intelligent de comptes rendus de réunion"
)

st.write(
    "Transformation des transcriptions en résumés "
    "structurés, décisions et plans d'action."
)

st.success("Environnement Streamlit opérationnel.")

st.divider()

st.subheader("Configuration des modèles")

col1, col2 = st.columns(2)

with col1:
    st.info(f"Modèle principal : {DEFAULT_MODEL}")

with col2:
    st.info(f"Modèle de comparaison : {ALTERNATIVE_MODEL}")
