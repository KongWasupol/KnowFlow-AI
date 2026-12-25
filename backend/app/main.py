from fastapi import FastAPI

app = FastAPI(
    title="KnowFlow AI API",
    description="AI-powered knowledge assistant using RAG.",
    version="0.1.0"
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
