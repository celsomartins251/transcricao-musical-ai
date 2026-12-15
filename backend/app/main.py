import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes.analysis import router as analysis_router, WORK_DIR

app = FastAPI(title="Transcrição Musical AI", description="Separação de áudio e análise musical.", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["*"])
app.mount("/files", StaticFiles(directory=str(WORK_DIR)), name="files")

@app.get("/health")
async def health():
    return {"status":"ok","service":"transcricao-musical-ai","ai_pipeline":"demucs_librosa"}

app.include_router(analysis_router, prefix="/api")
