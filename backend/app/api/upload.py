# from fastapi import APIRouter, UploadFile, File
# import tempfile
# import os
# import sys

# sys.path.append(os.path.abspath("backend"))
# from app.core.loaders import load_documents
# from app.core.chunking import chunk_documents
# from app.core.embeddings import EmbeddingModel
# from app.core.vectorstore import FaissVectorStore

# router = APIRouter(prefix="/upload", tags=["Upload"])

# embedder = EmbeddingModel()
# vector_store = FaissVectorStore(embedding_dim=384)


# @router.post("/")
# async def upload_file(file: UploadFile = File(...)):
#     suffix = os.path.splitext(file.filename)[1]

#     with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
#         tmp.write(await file.read())
#         tmp_path = tmp.name

#     try:
#         documents = load_documents(tmp_path)
#         chunks = chunk_documents(documents)

#         texts = [c.page_content for c in chunks]
#         metadata = [{"source": file.filename} for _ in chunks]

#         embeddings = embedder.embed_texts(texts)
#         vector_store.add(embeddings, texts, metadata)

#         return {
#             "status": "success",
#             "chunks_added": len(texts),
#             "file": file.filename
#         }

#     finally:
#         os.remove(tmp_path)


from fastapi import APIRouter, UploadFile, File
import tempfile
import os

from app.core.loaders import load_documents
from app.core.chunking import chunk_documents
from app.core.knowledge_base import add_documents

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1]

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        documents = load_documents(tmp_path)
        chunks = chunk_documents(documents)

        texts = [c.page_content for c in chunks]
        metadata = [{"source": file.filename} for _ in chunks]

        # ✅ ADD TO SHARED KNOWLEDGE BASE
        add_documents(texts, metadata)

        return {
            "status": "success",
            "chunks_added": len(texts),
            "file": file.filename
        }

    finally:
        os.remove(tmp_path)
