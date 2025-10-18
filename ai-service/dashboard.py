import streamlit as st
import pandas as pd
import json
import os

st.set_page_config(page_title="AI Gateway Dashboard", layout="wide")

st.title("🧠 AI-Powered API Gateway Dashboard")

if os.path.exists("logs.json"):
    with open("logs.json", "r") as f:
        logs = [json.loads(line) for line in f.readlines()]
    df = pd.DataFrame(logs)

    st.subheader("📈 Recent Decisions")
    st.dataframe(df.tail(20))

    st.subheader("📊 Decision Distribution")
    st.bar_chart(df["decision"].value_counts())

    st.subheader("🔥 Average Risk Score")
    st.metric("Mean Risk Score", round(df["risk_score"].mean(), 3))
else:
    st.warning("Henüz logs.json bulunamadı.")
