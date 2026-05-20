import streamlit as st
import pandas as pd
import plotly.express as px
import re
APP_TITLE = "Azure Text Analytics Dashboard"

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.markdown('''
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1180px;}
[data-testid="stMetricValue"] {font-size: 1.65rem;}
.small-note {color: #5f6368; font-size: 0.92rem;}
</style>
''', unsafe_allow_html=True)


POS = {"great", "excellent", "fast", "happy", "love", "improved", "good"}
NEG = {"bad", "slow", "issue", "delay", "angry", "poor", "problem"}
def analyze(text):
    words = re.findall(r"[A-Za-z]+", text.lower())
    score = sum(w in POS for w in words) - sum(w in NEG for w in words)
    sentiment = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    entities = re.findall(r"[A-Z][a-z]+(?:\s[A-Z][a-z]+)*", text)
    return sentiment, sorted(set(entities))[:10]

st.title(APP_TITLE)
st.caption("Local demo of the same workflow: sentiment, entity extraction, and operational feedback triage.")
text = st.text_area("Customer feedback", "The Azure migration was excellent, but Toronto support had a slow response on Monday.", height=180)
sentiment, entities = analyze(text)
st.metric("Detected sentiment", sentiment.title())
st.subheader("Named entities")
st.write(entities or "No title-case entities found.")
sample = pd.DataFrame({"category": ["positive", "neutral", "negative"], "count": [42, 18, 9]})
st.plotly_chart(px.bar(sample, x="category", y="count", color="category"), use_container_width=True)
