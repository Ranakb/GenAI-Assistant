# Streaming Architecture Overview

## System Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          FRONTEND (React + Vite)                         │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ChatPage.jsx                                                            │
│  ├─ useStreamingChat() ────────────────┐                                │
│  │  ├─ Opens WebSocket to /ws/query   │                                │
│  │  ├─ Sends: {"question": "..."}    │                                │
│  │  ├─ Receives: tokens incrementally │                                │
│  │  └─ Updates messages state         │                                │
│  │                                    │                                │
│  ├─ ChatWindow (displays messages)    │                                │
│  │  ├─ ChatMessage.jsx (with typing) │                                │
│  │  │  ├─ Typing animation (bouncing) │                                │
│  │  │  ├─ Sources list               │                                │
│  │  │  └─ Category badge             │                                │
│  │  └─ Scrolls to latest              │                                │
│  │                                    │                                │
│  ├─ ChatInput.jsx                     │                                │
│  │  ├─ Input field                    │                                │
│  │  ├─ Send button                    │                                │
│  │  └─ Stop button (when streaming)   │                                │
│  │                                    │                                │
│  └─ FileUpload.jsx (unchanged)        │                                │
│                                       │                                │
└───────────────────────────────┬───────┴────────────────────────────────┘
                                │
                                │ WebSocket
                                │ ws://localhost:8000/ws/query
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI + LangChain)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  main.py                                                                 │
│  ├─ app = FastAPI(...)                                                  │
│  ├─ CORS enabled                                                        │
│  ├─ register query_router (REST /query)                                │
│  ├─ register query_stream_router (WebSocket /ws/query) ◄──┐            │
│  └─ register upload_router (REST /upload)                 │            │
│                                                            │            │
│  api/query_stream.py ◄─────────────────────────────────────┘            │
│  ├─ @router.websocket("/ws/query")                                     │
│  ├─ websocket_query(websocket):                                        │
│  │  1. Accept connection                                              │
│  │  2. Receive {"question": "..."}                                    │
│  │  3. Check guardrails (prompt injection)                            │
│  │  4. Search knowledge base (FAISS)                                  │
│  │  5. Classify query (knowledge vs general)                          │
│  │  6. Send metadata (category, sources)                              │
│  │  7. Stream response:                                               │
│  │     - General → stream LLM direct                                  │
│  │     - Knowledge → stream RAG pipeline                              │
│  │  8. Send completion signal                                         │
│  │                                                                     │
│  └─ ConnectionManager:                                                 │
│     ├─ Tracks active WebSocket connections                            │
│     └─ Handles connect/disconnect                                     │
│                                                                         │
│  core/llm_stream.py                                                    │
│  ├─ stream_llm_response(query)                                        │
│  │  ├─ Creates Ollama LLM                                            │
│  │  ├─ Uses TokenStreamCallback                                      │
│  │  └─ Yields tokens as they arrive                                  │
│  │                                                                    │
│  └─ get_streaming_llm()                                              │
│     └─ Returns LLM instance for streaming                            │
│                                                                       │
│  core/rag_pipeline_stream.py                                          │
│  ├─ stream_rag(query, retrieved_chunks)                             │
│  │  ├─ Builds context from chunks                                   │
│  │  ├─ Creates prompt with system instructions                      │
│  │  └─ Yields tokens from stream_llm_response                       │
│  │                                                                  │
│  core/guardrails.py (existing)                                      │
│  └─ is_prompt_injection(query) ◄─ Checks for malicious patterns    │
│                                                                     │
│  core/knowledge_base.py (existing)                                  │
│  ├─ Singleton _embedder (EmbeddingModel)                            │
│  ├─ Singleton _vector_store (FaissVectorStore)                      │
│  └─ search_documents(query) ◄─ Returns top-k chunks                 │
│                                                                     │
│  agents/router.py (existing)                                        │
│  └─ classify_query(query) ◄─ Returns "knowledge" or "general"       │
│                                                                     │
│  agents/graph.py (existing)                                         │
│  └─ Agent graph (only used in REST endpoint, not WebSocket)         │
│                                                                     │
│  utils/logger.py (existing)                                         │
│  └─ log_request(start_time, query, category)                        │
│                                                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

## Message Protocol Timeline

```
TIME    CLIENT                          SERVER
─────────────────────────────────────────────────────────────────

T0      [Opens WebSocket]
        ─────────────────────────────────────────►
                                        [Accept connection]

T1      {question: "What is RAG?"}
        ─────────────────────────────────────────►
                                        [Run guardrails]
                                        [Search FAISS]
                                        [Classify query]

T2                                      {type: "metadata", ...}
        ◄─────────────────────────────────────────
        [Typing animation starts]

T3                                      {type: "token", "RAG"}
        ◄─────────────────────────────────────────
        [Display: "RAG"]

T4                                      {type: "token", " stands"}
        ◄─────────────────────────────────────────
        [Display: "RAG stands"]

T5                                      {type: "token", " for"}
        ◄─────────────────────────────────────────
        [Display: "RAG stands for"]

...     [More tokens stream in]         [LLM generates...]

TN                                      {type: "done", ...}
        ◄─────────────────────────────────────────
        [Remove animation]
        [Show final answer]

TN+1    [Optional: Send next query or close]
```

## Data Flow: Knowledge Query

```
User Input: "What is machine learning?"
    │
    ▼
┌─────────────────────────────┐
│ Guardrail Check             │
│ (prompt_injection scan)     │
└──────────────┬──────────────┘
               │ ✅ Pass
               ▼
┌─────────────────────────────┐
│ Query Classification        │
│ LLM: "knowledge" or         │
│      "general"?             │
└──────────────┬──────────────┘
               │
               ├─→ "general"    → Direct LLM streaming
               │
               └─→ "knowledge"  → RAG Pipeline
                                    │
                                    ▼
                        ┌──────────────────────────┐
                        │ Embed Query (384 dims)   │
                        └──────────────┬───────────┘
                                       │
                                       ▼
                        ┌──────────────────────────┐
                        │ FAISS Search (L2 dist)   │
                        │ Top-k chunks retrieved   │
                        └──────────────┬───────────┘
                                       │
                                       ▼
                        ┌──────────────────────────┐
                        │ Build RAG Prompt         │
                        │ + System instructions    │
                        │ + Context chunks        │
                        │ + User question         │
                        └──────────────┬───────────┘
                                       │
                                       ▼
                        ┌──────────────────────────┐
                        │ Stream LLM Response      │
                        │ Token → Token → Token    │
                        └──────────────┬───────────┘
                                       │
                                       ▼
                    Yield tokens to frontend
                    (Client streams to UI)
```

## Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                      React Component Tree                     │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  App                                                         │
│  └─ ChatPage                                                 │
│     ├─ useStreamingChat (custom hook)                        │
│     │  ├─ [messages] state                                  │
│     │  ├─ [loading] state                                   │
│     │  ├─ WebSocket ref                                     │
│     │  └─ sendMessage() / stopStreaming()                   │
│     │                                                        │
│     ├─ FileUpload                                            │
│     │  └─ Calls uploadFile() API                            │
│     │                                                        │
│     ├─ ChatWindow                                            │
│     │  ├─ Maps messages array                               │
│     │  └─ ChatMessage (for each)                            │
│     │     ├─ Shows text (streaming or static)               │
│     │     ├─ Shows typing animation if streaming            │
│     │     ├─ Shows category badge                           │
│     │     └─ Shows sources list                             │
│     │                                                        │
│     └─ ChatInput                                             │
│        ├─ Input field (disabled when loading)               │
│        ├─ Send button (enabled when not loading)            │
│        └─ Stop button (enabled when loading)                │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## File Dependency Graph

```
Frontend:
  ChatPage.jsx
    ├─ useStreamingChat.js
    │  └─ (WebSocket API)
    ├─ ChatWindow.jsx
    │  └─ ChatMessage.jsx
    ├─ ChatInput.jsx
    └─ FileUpload.jsx
       └─ uploadApi.js

Backend:
  main.py
    ├─ query_stream_router
    │  └─ api/query_stream.py
    │     ├─ core/guardrails.py
    │     ├─ core/knowledge_base.py
    │     │  ├─ core/embeddings.py
    │     │  └─ core/vectorstore.py
    │     ├─ core/rag_pipeline_stream.py
    │     │  ├─ core/llm_stream.py
    │     │  └─ core/llm.py
    │     ├─ agents/router.py
    │     └─ utils/logger.py
    ├─ query_router (REST, unchanged)
    └─ upload_router (REST, unchanged)

Tests:
  scripts/test_streaming.py
    ├─ core/llm_stream.py
    ├─ core/rag_pipeline_stream.py
    ├─ core/knowledge_base.py
    └─ core/embeddings.py
```

## Technology Stack

```
Frontend:
  ├─ React 18
  ├─ WebSocket API (browser native)
  ├─ Vite (build tool)
  └─ CSS (animations)

Backend:
  ├─ FastAPI (framework)
  ├─ Uvicorn (ASGI server)
  ├─ WebSocket (starlette)
  ├─ LangChain (LLM integration)
  │  ├─ langchain-community
  │  ├─ Ollama (local LLM)
  │  └─ sentence-transformers (embeddings)
  ├─ FAISS (vector search)
  └─ Python 3.8+

Infrastructure:
  └─ Docker-ready (see Dockerfile)
```

---

**Updated:** January 2026  
**Status:** ✅ Streaming feature complete and documented
