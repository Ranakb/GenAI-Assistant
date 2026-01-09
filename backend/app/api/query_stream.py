"""
Streaming query endpoint using WebSocket.
Supports real-time token-by-token response streaming (ChatGPT-style).
"""
import json
import time
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.guardrails import is_prompt_injection
from app.core.knowledge_base import search_documents
from app.agents.graph import build_agent_graph
from app.agents.router import classify_query
from app.core.rag_pipeline_stream import stream_rag
from app.core.llm import get_llm
from app.utils.logger import log_request

router = APIRouter()


class ConnectionManager:
    """Manages active WebSocket connections."""
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass


manager = ConnectionManager()


@router.websocket("/ws/query")
async def websocket_query(websocket: WebSocket):
    """
    WebSocket endpoint for streaming query responses.
    
    Expected message format (JSON):
    {
        "question": "What is RAG?",
        "session_id": "optional-session-uuid"
    }
    
    Response format (JSON, sent incrementally):
    {"type": "token", "data": "token_text"}
    {"type": "metadata", "data": {"category": "knowledge", "sources": ["doc.pdf"]}}
    {"type": "done"}
    {"type": "error", "data": "error message"}
    """
    await manager.connect(websocket)
    start_time = time.time()
    
    try:
        # Receive initial query
        data = await websocket.receive_text()
        request = json.loads(data)
        question = request.get("question", "")
        
        # Validate question
        if not question:
            await websocket.send_json({"type": "error", "data": "Question cannot be empty"})
            return
        
        # Guardrail check
        if is_prompt_injection(question):
            await websocket.send_json({"type": "error", "data": "Potential prompt injection detected"})
            return
        
        # Search knowledge base
        retrieved_chunks = search_documents(question)
        
        # Classify query
        category = classify_query(question)
        
        # Send metadata (category and sources) first
        sources = list({c["metadata"]["source"] for c in retrieved_chunks})
        await websocket.send_json({
            "type": "metadata",
            "data": {
                "category": category,
                "sources": sources,
                "chunks_retrieved": len(retrieved_chunks)
            }
        })
        
        # Stream response based on category
        if category == "general":
            # General question: stream LLM response directly
            llm = get_llm()
            full_response = ""
            
            # For now, invoke normally and stream chunks
            # In a production system, use LLM streaming if available
            response = llm.invoke(question)
            
            # Simulate streaming by sending in chunks
            chunk_size = 10
            for i in range(0, len(response), chunk_size):
                token = response[i:i+chunk_size]
                await websocket.send_json({"type": "token", "data": token})
                full_response += token
        else:
            # Knowledge question: stream RAG response with confidence and evidence
            full_response = ""
            
            # Get token generator and metadata
            from app.core.rag_pipeline_stream import stream_rag_with_metadata
            token_gen, metadata = stream_rag_with_metadata(question, retrieved_chunks)
            
            # Stream tokens
            for token in token_gen:
                if token:
                    await websocket.send_json({"type": "token", "data": token})
                    full_response += token
            
            # Send confidence score
            await websocket.send_json({
                "type": "confidence",
                "data": {
                    "score": metadata["confidence"],
                    "num_chunks": metadata["num_chunks_used"]
                }
            })
            
            # Send evidence snippets
            await websocket.send_json({
                "type": "evidence",
                "data": metadata["evidence"]
            })
        
        # Log request
        log_request(start_time, question, category)
        
        # Send completion signal
        await websocket.send_json({
            "type": "done",
            "data": {
                "full_response": full_response,
                "latency_seconds": time.time() - start_time
            }
        })
        
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "data": str(e)
        })
        manager.disconnect(websocket)
