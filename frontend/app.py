import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent.graph import run
from agent.router import extract_ticker

st.set_page_config(
    page_title="AI Trading Agent",
    page_icon="📈",
    layout="centered",
)

st.title("📈 AI Trading Agent")
st.caption("Ask about any stock — get live market data, technical analysis, and options strategies.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

EXAMPLES = [
    "Analyze NVDA options strategies",
    "What are bullish plays on AAPL?",
    "Give me a bearish setup for TSLA",
    "Iron condor opportunities on SPY",
]

if not st.session_state.messages:
    st.markdown("**Try one of these:**")
    cols = st.columns(2)
    for i, example in enumerate(EXAMPLES):
        if cols[i % 2].button(example, use_container_width=True):
            st.session_state.pending_query = example
            st.rerun()

query = st.chat_input("e.g. Analyze NVDA options strategies...")

if not query and "pending_query" in st.session_state:
    query = st.session_state.pop("pending_query")

if query:
    ticker = extract_ticker(query)

    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.status(f"Analyzing **{ticker}**...", expanded=True) as status:
            st.write("Fetching market data and options chain...")
            st.write("Running technical analysis...")
            st.write("Searching recent news...")
            st.write("Generating options strategies...")
            try:
                response = run(query)
                status.update(label=f"Analysis complete for **{ticker}**", state="complete", expanded=False)
            except Exception as e:
                status.update(label="Error", state="error", expanded=True)
                response = f"Something went wrong: {e}"

        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

with st.sidebar:
    st.header("About")
    st.markdown(
        "This agent combines **live market data**, "
        "**technical indicators**, and **AI reasoning** "
        "to generate options strategy ideas.\n\n"
        "**Data sources**\n"
        "- Alpaca Markets (quotes, bars, options chain)\n"
        "- Tavily (news & sentiment)\n\n"
        "**Indicators computed**\n"
        "- RSI(14), MACD(12,26,9)\n"
        "- Bollinger Bands(20,2), ATR(14)\n"
        "- MA 20/50/200, volume ratio\n\n"
        "---\n"
        "_Not financial advice. For educational use only._"
    )
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
