from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.documents import router as documents_router

app = FastAPI(
    title="KnowFlow AI API",
    description="AI-powered knowledge assistant using RAG.",
    version="0.1.0"
)

app.include_router(documents_router)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to KnowFlow AI!"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy"
    }
