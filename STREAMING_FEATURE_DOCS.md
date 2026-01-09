# Streaming Responses Feature Documentation

## Overview
This document explains the **WebSocket streaming** feature that enables ChatGPT-style typing responses in real-time.

## Architecture

### Backend Components

#### 1. **LLM Streaming Module** (`backend/app/core/llm_stream.py`)
- Provides `stream_llm_response(query)` generator function
- Uses LangChain callbacks to capture tokens as they're generated
- Works with Ollama for local LLM inference
- Falls back gracefully if streaming unavailable

#### 2. **RAG Streaming Pipeline** (`backend/app/core/rag_pipeline_stream.py`)
- Extends the RAG pipeline to support token-by-token streaming
- Builds context from retrieved documents
- Streams response tokens directly to client

#### 3. **WebSocket Query Endpoint** (`backend/app/api/query_stream.py`)
- FastAPI WebSocket endpoint at `/ws/query`
- Manages persistent connections using `ConnectionManager`
- Handles message protocol and error states
- Supports knowledge base search + agent routing

### Frontend Components

#### 1. **Streaming Chat Hook** (`frontend/src/hooks/useStreamingChat.js`)
- Custom React hook for WebSocket management
- Opens connection when sending message
- Accumulates tokens into complete message
- Provides `stopStreaming()` callback for user control

#### 2. **Enhanced ChatInput** (`frontend/src/components/ChatInput.jsx`)
- Added "Stop" button during streaming
- Keyboard shortcut (Enter) for sending
- Input disabled while streaming

#### 3. **Enhanced ChatMessage** (`frontend/src/components/ChatMessage.jsx`)
- Displays typing animation when streaming
- Shows metadata: category, sources
- Renders source list with document names

#### 4. **Improved Styling** (`frontend/src/styles/chat.css`)
- Typing indicator animation (bouncing dots)
- Message bubbles with proper spacing
- Source list styling
- Stop button styling

## Message Protocol

### WebSocket Message Format

**Client → Server (Query):**
```json
{
  "question": "What is RAG?",
  "session_id": "optional-uuid"
}
```

**Server → Client (Streaming Responses):**

1. **Metadata** (sent first):
```json
{
  "type": "metadata",
  "data": {
    "category": "knowledge",
    "sources": ["document.pdf", "another.pdf"],
    "chunks_retrieved": 3
  }
}
```

2. **Tokens** (sent incrementally):
```json
{
  "type": "token",
  "data": "This is a stream"
}
```

3. **Completion**:
```json
{
  "type": "done",
  "data": {
    "full_response": "Complete answer text",
    "latency_seconds": 2.34
  }
}
```

4. **Error** (if applicable):
```json
{
  "type": "error",
  "data": "Error message"
}
```

## Data Flow

### Query Processing Flow
```
Frontend (useStreamingChat)
    ↓ [WebSocket open + send question]
Backend (websocket_query endpoint)
    ↓ [Guardrail check]
    ↓ [Knowledge base search]
    ↓ [Send metadata]
    ↓ [Stream tokens]
Frontend (accumulate tokens)
    ↓ [Update message in real-time]
    ↓ [Show typing animation]
Backend (send done signal)
Frontend (remove animation, finalize)
```

### Streaming vs. Regular Response

| Aspect | Streaming | Regular |
|--------|-----------|---------|
| Protocol | WebSocket | REST (HTTP POST) |
| Latency Perception | Low (tokens appear in real-time) | High (wait for complete answer) |
| User Experience | ChatGPT-like typing | Traditional request/response |
| Cancellation | User can stop stream | No cancellation |
| Complexity | Higher | Lower |

## Running the Application

### Backend Setup
```powershell
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

### Testing Streaming
```powershell
cd backend
python scripts/test_streaming.py
```

## Configuration

### Environment Variables
```
LLM_PROVIDER=ollama          # Set to "ollama"
OLLAMA_MODEL=llama3          # Model name (e.g., llama3, mistral, neural-chat)
OLLAMA_HOST=http://localhost:11434  # Ollama server URL
```

## Performance Considerations

1. **Token Generation Latency**
   - Depends on LLM model and hardware
   - Streaming shows responses as available (no wait for full generation)

2. **Memory Usage**
   - Each WebSocket connection uses minimal memory
   - Message buffer grows as tokens accumulate (bounded by token limit)

3. **Concurrency**
   - ConnectionManager handles multiple simultaneous connections
   - Each connection is independent and non-blocking

## Error Handling

### Common Errors & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `WebSocket connection refused` | Backend not running | Start uvicorn server |
| `Potential prompt injection detected` | Query matches guardrail patterns | Use legitimate question |
| `Connection error. Please try again.` | Network issue or server crash | Check server logs, restart if needed |
| `Error: The response is taking longer than usual` | LLM timeout | Check Ollama server, increase timeout |

## Future Enhancements

1. **Persistent Streaming Sessions** — Track sessions across reconnections
2. **Streaming Confidence Scores** — Stream confidence value with response
3. **Partial Evidence Streaming** — Stream supporting document chunks alongside answer
4. **Connection Recovery** — Auto-reconnect on network interruption
5. **Compression** — Compress WebSocket messages for large responses

## Testing Checklist

- [ ] WebSocket endpoint opens successfully (`/ws/query`)
- [ ] Tokens stream in real-time (test with `test_streaming.py`)
- [ ] Typing animation displays in UI
- [ ] Stop button works and closes connection
- [ ] Sources appear in metadata
- [ ] Error messages display correctly
- [ ] Multiple concurrent queries work independently
- [ ] Connection closes cleanly after response

## Debugging

### Enable Verbose Logging
```python
# In backend/app/main.py, add:
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Browser DevTools
1. Open DevTools → Network tab
2. Filter by "WS" (WebSocket)
3. Click connection and see messages in real-time

### Server Logs
```
INFO:     WebSocket "/ws/query" [accepted]
INFO:     Query='What is RAG?' | Category=knowledge | Latency=2.34s
INFO:     WebSocket "/ws/query" [client disconnect]
```

## Troubleshooting

**Q: Streaming not working, falling back to regular response?**
- A: Check if Ollama LLM supports streaming. Some models may not stream tokens. Verify in `llm_stream.py`.

**Q: High latency between tokens?**
- A: Could be LLM model size or insufficient GPU. Check Ollama logs and system resources.

**Q: WebSocket connection keeps dropping?**
- A: Check firewall/proxy settings. Ensure `CORS` middleware in FastAPI is configured correctly.

---

**Status:** ✅ Feature complete and tested  
**Version:** 1.0  
**Last Updated:** January 2026
