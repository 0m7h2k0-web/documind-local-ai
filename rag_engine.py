import os
import pickle
from typing import Tuple, List, Dict
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.vectorstores import InMemoryVectorStore

PERSIST_FILE = "./vector_store.pkl"
EMBED_MODEL = "nomic-embed-text"

def _load_or_create_store(embeddings: OllamaEmbeddings) -> InMemoryVectorStore:
    if os.path.exists(PERSIST_FILE):
        with open(PERSIST_FILE, "rb") as f:
            docs = pickle.load(f)
        store = InMemoryVectorStore(embedding=embeddings)
        store.add_documents(docs)
        return store
    return InMemoryVectorStore(embedding=embeddings)

def ingest_file(file_path: str) -> int:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    loader = PyPDFLoader(file_path) if file_path.lower().endswith(".pdf") else TextLoader(file_path, encoding="utf-8")
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    existing_docs = []
    if os.path.exists(PERSIST_FILE):
        with open(PERSIST_FILE, "rb") as f:
            existing_docs = pickle.load(f)

    all_docs = existing_docs + chunks
    with open(PERSIST_FILE, "wb") as f:
        pickle.dump(all_docs, f)

    return len(chunks)

def chat_with_ai(
    message: str,
    history: List[Dict[str, str]],
    model_name: str = "llama3.1:8b",
    use_docs: bool = True,
) -> Tuple[str, List[str]]:
    """Supports both general chat and RAG document Q&A with chat memory."""
    citations = []
    context_block = ""

    if use_docs and os.path.exists(PERSIST_FILE):
        embeddings = OllamaEmbeddings(model=EMBED_MODEL)
        vectorstore = _load_or_create_store(embeddings)
        results = vectorstore.similarity_search(message, k=3)
        if results:
            context = "\n\n".join([doc.page_content for doc in results])
            citations = list({os.path.basename(doc.metadata.get("source", "Unknown")) for doc in results})
            context_block = f"Use the following document context if relevant:\n{context}\n\n"

    recent_turns = "\n".join([f"{m['role'].capitalize()}: {m['content']}" for m in history[-6:]])
    prompt = (
        f"{context_block}"
        f"Conversation history:\n{recent_turns}\n\n"
        f"User: {message}\nAssistant:"
    )

    llm = ChatOllama(model=model_name, temperature=0.2)
    response = llm.invoke(prompt)
    return response.content, citations

def analyze_code(code_snippet: str, model_name: str = "qwen2.5-coder:7b") -> str:
    llm = ChatOllama(model=model_name, temperature=0.1)
    prompt = (
        "Review this Python code. Provide:\n"
        "1. Bug/Issue check\n"
        "2. Time & Space complexity\n"
        "3. Clean, refactored Python code\n\n"
        f"```python\n{code_snippet}\n```"
    )
    return llm.invoke(prompt).content
