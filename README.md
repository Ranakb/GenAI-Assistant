# GenAI Enterprise Assistant

An end-to-end GenAI-powered enterprise assistant built with **FastAPI**, **React (Vite)**, and **RAG architecture**.

## 🚀 Features
- Document upload (PDF, CSV, DOCX)
- Retrieval-Augmented Generation (RAG)
- Context-aware Q&A over uploaded documents
- FAISS vector store
- Ollama LLM integration
- Confidence scoring (planned)
- Source attribution (planned)

## 🧠 Architecture
- **Backend:** FastAPI, FAISS, LangChain, Ollama
- **Frontend:** React + Vite
- **Embeddings:** Sentence Transformers
- **Vector Store:** FAISS

## 📂 Project Structure

backend/

## 🛠️ Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

frontend/
🛠️ Setup

frontend
cd frontend
npm install
npm run dev
