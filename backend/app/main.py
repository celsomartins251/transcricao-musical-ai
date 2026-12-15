from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.analysis import router as analysis_router

app = FastAPI(
    title="Transcrição Musical AI",
    description="API inicial para análise musical assistida por IA.",
    version="0.1.0",
)

# Em produção, substitua "*" pelo domínio exato do frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "transcricao-musical-ai", "ai_pipeline": "not_configured"}

app.include_router(analysis_router, prefix="/api")
