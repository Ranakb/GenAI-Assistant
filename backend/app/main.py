from fastapi import FastAPI
# from app.api.query import router as query_router
from fastapi.middleware.cors import CORSMiddleware
from .api.query import router as query_router
from .api.query_stream import router as query_stream_router
from .api.upload import router as upload_router
from .api.admin import router as admin_router
from dotenv import load_dotenv
load_dotenv()


app = FastAPI(title="GenAI Enterprise Assistant")
# 🔥 CORS MIDDLEWARE (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # allow React (localhost:5173)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "GenAI Enterprise Assistant API is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(query_router)
app.include_router(query_stream_router)
app.include_router(upload_router)
app.include_router(admin_router)
