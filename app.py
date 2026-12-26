import os
import json
import tempfile
import streamlit as st
from rag_engine import ingest_file, chat_with_ai, analyze_code, PERSIST_FILE
from finance_engine import analyze_stock

CHAT_FILE = "./chat_history.json"

def load_chats():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_chats(messages):
    with open(CHAT_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=2)

st.set_page_config(page_title="DocuMind Local WebUI", page_icon="🧠", layout="wide")

with st.sidebar:
    st.title("🧠 DocuMind WebUI")
    selected_model = st.selectbox(
        "Active Local Model",
        ["llama3.1:8b", "qwen2.5-coder:7b", "deepseek-r1:8b"],
        index=0,
    )
    use_rag = st.toggle("Use Uploaded Documents (RAG)", value=True)

    st.divider()
    st.subheader("📂 Knowledge Base")
    uploaded_file = st.file_uploader("Upload PDF, TXT, or PY", type=["pdf", "txt", "py"])
    if uploaded_file and st.button("Index Document", use_container_width=True):
        with st.spinner("Embedding locally..."):
            suffix = os.path.splitext(uploaded_file.name)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name
            chunks = ingest_file(tmp_path)
            os.remove(tmp_path)
            st.success(f"Added {chunks} chunks from {uploaded_file.name}")

    if os.path.exists(PERSIST_FILE):
        if st.button("Clear Indexed Docs", use_container_width=True):
            os.remove(PERSIST_FILE)
            st.rerun()

    if st.button("Clear Saved Chat History", use_container_width=True):
        st.session_state.messages = []
        if os.path.exists(CHAT_FILE):
            os.remove(CHAT_FILE)
        st.rerun()

tab1, tab2, tab3 = st.tabs([
    "💬 Local AI & Doc Chat",
    "📈 Quantitative Finance Analyzer",
    "🛠️ Python Code Debugger"
])

with tab1:
    if "messages" not in st.session_state:
        st.session_state.messages = load_chats()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("citations"):
                st.caption(f"Sources: {', '.join(msg['citations'])}")

    if prompt := st.chat_input(f"Message {selected_model}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        save_chats(st.session_state.messages)
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner(f"Thinking with {selected_model}..."):
                reply, citations = chat_with_ai(
                    prompt,
                    st.session_state.messages[:-1],
                    model_name=selected_model,
                    use_docs=use_rag,
                )
                st.markdown(reply)
                if citations:
                    st.caption(f"Sources: {', '.join(citations)}")
        st.session_state.messages.append({"role": "assistant", "content": reply, "citations": citations})
        save_chats(st.session_state.messages)

with tab2:
    col1, col2 = st.columns([2, 1])
    ticker = col1.text_input("Stock Ticker (e.g., RELIANCE.NS, TCS.NS, AAPL)", value="RELIANCE.NS")
    period = col2.selectbox("Timeframe", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)

    if st.button("Analyze Ticker"):
        try:
            with st.spinner("Fetching market data..."):
                result = analyze_stock(ticker, period)
                currency = "₹" if ticker.upper().endswith((".NS", ".BO")) else "$"
                m1, m2, m3 = st.columns(3)
                m1.metric("Latest Close", f"{currency}{result['metrics']['latest_close']}")
                m2.metric("20-Day SMA", f"{currency}{result['metrics']['sma_20']}")
                m3.metric("Daily Volatility", f"{result['metrics']['daily_volatility_pct']}%")
                st.plotly_chart(result["figure"], use_container_width=True)
        except Exception as e:
            st.error(str(e))

with tab3:
    st.caption(f"Running code review using **{selected_model}**")
    code_input = st.text_area("Paste your Python function or script:", height=220)
    if st.button("Analyze & Refactor") and code_input:
        with st.spinner(f"Reviewing with {selected_model}..."):
            review = analyze_code(code_input, model_name=selected_model)
            st.markdown(review)
