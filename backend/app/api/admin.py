"""
Admin API endpoints for knowledge base management.
Includes stats, persistence control, and clearing operations.
"""
from fastapi import APIRouter, HTTPException
from app.core.knowledge_base import get_stats, clear_knowledge_base

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def get_knowledge_base_stats():
    """
    Get statistics about the knowledge base.
    
    Returns:
        {
            "total_vectors": int,
            "embedding_dim": int,
            "texts_count": int,
            "metadata_count": int
        }
    """
    try:
        stats = get_stats()
        return {
            "status": "ok",
            "data": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
def clear_kb():
    """
    Clear all knowledge from the knowledge base.
    ⚠️ WARNING: This operation is irreversible!
    
    Returns:
        {"status": "cleared"}
    """
    try:
        clear_knowledge_base()
        return {"status": "cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
def admin_health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "Admin API is running"
    }
