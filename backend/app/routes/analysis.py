from fastapi import APIRouter, File, HTTPException, UploadFile

router = APIRouter(tags=["analysis"])
MAX_FILE_SIZE = 100 * 1024 * 1024
ALLOWED_TYPES = {
    "audio/mpeg", "audio/wav", "audio/x-wav", "audio/mp4",
    "audio/aac", "audio/flac", "audio/ogg", "audio/webm",
    "application/octet-stream",
}

@router.post("/analysis")
async def submit_analysis(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Formato de áudio não suportado.")

    content = await file.read(MAX_FILE_SIZE + 1)
    if not content:
        raise HTTPException(status_code=400, detail="O arquivo está vazio.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="O arquivo excede o limite de 100 MB.")

    # Etapa inicial: recebe e valida o arquivo. O pipeline de IA será conectado
    # em uma etapa posterior; nenhum resultado musical é inventado aqui.
    return {
        "status": "received",
        "filename": file.filename,
        "size_bytes": len(content),
        "message": "Áudio recebido. Pipeline de análise por IA ainda não configurado.",
        "available": {
            "source_separation": False,
            "note_transcription": False,
            "chord_recognition": False,
            "midi_export": False,
            "musicxml_export": False,
        },
    }
