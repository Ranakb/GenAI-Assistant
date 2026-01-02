import sys
import os
import time

sys.path.append(os.path.abspath("backend"))

# from fastapi import APIRouter
# from pydantic import BaseModel

# from app.utils.logger import log_request
# from app.agents.graph import build_agent_graph
# from app.evaluation.ragas_eval import run_ragas_eval
# from app.core.guardrails import is_prompt_injection
# from app.core.knowledge_base import knowledge_base


# # ✅ IMPORT SHARED KNOWLEDGE BASE
# from app.core.knowledge_base import vector_store, embedder

# router = APIRouter()

# # 🔒 Config (GLOBAL, READ-ONLY)
# ENABLE_EVAL = os.getenv("ENABLE_EVAL", "false").lower() == "true"

# # --- Agent ---
# agent = build_agent_graph()


# # --- Schema ---
# class QueryRequest(BaseModel):
#     question: str


# # --- Query Endpoint ---
# @router.post("/query")
# def query_agent(request: QueryRequest):

#     # 1️⃣ Guardrail
#     if is_prompt_injection(request.question):
#         return {
#             "error": "Potential prompt injection detected"
#         }

#     # 2️⃣ Retrieve from SHARED vector store (PDFs included)
#     # retrieved_chunks = vector_store.search(
#     #     embedder.embed_query(request.question)
#     # )
#     retrieved_chunks = knowledge_base.search(request.question)


#     # 3️⃣ Build agent state
#     state = {
#         "query": request.question,
#         "category": "",
#         "retrieved_chunks": retrieved_chunks,
#         "answer": ""
#     }

#     # 4️⃣ Run agent
#     start_time = time.time()
#     result = agent.invoke(state)
#     log_request(start_time, request.question, result["category"])

#     # 5️⃣ Optional Evaluation (RAGAS)
#     evaluation = {"status": "Evaluation disabled"}
#     if ENABLE_EVAL:
#         try:
#             evaluation = run_ragas_eval(
#                 question=request.question,
#                 answer=result["answer"],
#                 contexts=[c["text"] for c in retrieved_chunks]
#             )
#         except Exception as e:
#             evaluation = {"error": str(e)}

#     # 6️⃣ Response
#     return {
#         "question": request.question,
#         "category": result["category"],
#         "answer": result["answer"],
#         "sources": list(
#             {c["metadata"].get("source", "unknown") for c in retrieved_chunks}
#         ),
#         "evaluation": evaluation
#     }


import time
import os
from fastapi import APIRouter
from pydantic import BaseModel

from app.utils.logger import log_request
from app.agents.graph import build_agent_graph
from app.evaluation.ragas_eval import run_ragas_eval
from app.core.guardrails import is_prompt_injection
from app.core.knowledge_base import search_documents

router = APIRouter()

ENABLE_EVAL = os.getenv("ENABLE_EVAL", "false").lower() == "true"

agent = build_agent_graph()


class QueryRequest(BaseModel):
    question: str


@router.post("/query")
def query_agent(request: QueryRequest):

    if is_prompt_injection(request.question):
        return {"error": "Potential prompt injection detected"}

    # ✅ SEARCH SHARED VECTOR STORE
    retrieved_chunks = search_documents(request.question)

    state = {
        "query": request.question,
        "category": "",
        "retrieved_chunks": retrieved_chunks,
        "answer": ""
    }

    start_time = time.time()
    result = agent.invoke(state)
    log_request(start_time, request.question, result["category"])

    evaluation = {"status": "Evaluation disabled"}
    if ENABLE_EVAL:
        try:
            evaluation = run_ragas_eval(
                question=request.question,
                answer=result["answer"],
                contexts=[c["text"] for c in retrieved_chunks]
            )
        except Exception as e:
            evaluation = {"error": str(e)}

    return {
        "question": request.question,
        "category": result["category"],
        "answer": result["answer"],
        "sources": list({c["metadata"]["source"] for c in retrieved_chunks}),
        "evaluation": evaluation
    }
