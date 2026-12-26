🧠 DocuMind: Local AI, Quantitative Finance & Code Assistant




DocuMind is a 100% Python, privacy-first local AI workbench that combines Retrieval-Augmented Generation (RAG), quantitative financial analysis, and automated Python code review into a single modular web application and REST API—requiring zero external paid API keys.

✨ Key Features

1. 💬 Local AI & Knowledge Base Chat (RAG)
	• Upload PDF, TXT, or Python (.py) files to build a persistent local vector index (nomic-embed-text).
	• Switch dynamically between local Ollama models (llama3.1:8b, qwen2.5-coder:7b, deepseek-r1:8b) with source file citations and persistent local conversation history.
2. 📈 Quantitative Finance Analyzer
	• Fetch historical market data for Indian (NSE/BSE .NS / .BO with ₹ formatting) and global equities via yfinance.
	• Automatically compute 20-Day Simple Moving Average (SMA), 50-Day Exponential Moving Average (EMA), and daily volatility, rendered as interactive Plotly charts.
3. 🛠️ Python Code Debugger & Complexity Reviewer
	• Paste any Python function or script to receive an automated bug audit, Time & Space complexity analysis, and a clean refactored implementation.
4. ⚡ Dual Interface (Streamlit UI + FastAPI Backend)
	• Run the interactive multi-tab dashboard (app.py) or expose typed REST endpoints (/ask-docs, /analyze-ticker, /review-code) with Pydantic validation (api.py).

🏗️ Project Architecture

Show Code
Download diagram SVG

🚀 Getting Started


1. Prerequisites

• Python 3.10+
• Ollama installed and running locally
Pull the required local models once:
bash
ollama pull llama3.1:8b
ollama pull qwen2.5-coder:7b
ollama pull nomic-embed-text
Use code with caution.

2. Installation

Clone the repository and set up a virtual environment:
bash
git clone https://github.com/0m7h2k0-web/documind-local-ai.git
cd documind-local-ai

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
Use code with caution.

3. Run the Web Dashboard

bash
streamlit run app.py
Use code with caution.
Open http://localhost:8501 in your browser.

4. (Optional) Run the FastAPI Server

bash
uvicorn api:app --reload
Use code with caution.
Test endpoints interactively via Swagger UI at http://127.0.0.1:8000/docs.

🛠️ Tech Stack

• Language: Python 3
• Frontend: Streamlit
• Backend API: FastAPI, Uvicorn, Pydantic
• AI & RAG: LangChain, Ollama (llama3.1, qwen2.5-coder, nomic-embed-text)
• Data & Visualization: Pandas, yfinance, Plotly
