import os
import uuid
import shutil
import asyncio
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any

import librosa
import numpy as np
from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

router = APIRouter(tags=["analysis"])
MAX_FILE_SIZE = 100 * 1024 * 1024
ALLOWED_TYPES = {"audio/mpeg","audio/wav","audio/x-wav","audio/mp4","audio/aac","audio/flac","audio/ogg","audio/webm","application/octet-stream"}
JOBS: Dict[str, Dict[str, Any]] = {}
WORK_DIR = Path(os.getenv("TRANSCRICAO_WORKDIR", "/tmp/transcricao-musical-ai"))
WORK_DIR.mkdir(parents=True, exist_ok=True)

NOTES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
CHORD_TEMPLATES = {
    "": [0,4,7], "m": [0,3,7], "dim": [0,3,6], "aug": [0,4,8],
    "7": [0,4,7,10], "maj7": [0,4,7,11], "m7": [0,3,7,10],
    "m7b5": [0,3,6,10], "sus4": [0,5,7], "sus2": [0,2,7]
}

def estimate_harmony(y, sr):
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    profile = np.mean(chroma, axis=1)
    key_profiles = {
        "major": np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]),
        "minor": np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
    }
    key_scores = []
    for mode, template in key_profiles.items():
        for root in range(12):
            key_scores.append((float(np.corrcoef(profile, np.roll(template, root))[0,1]), NOTES[root], mode))
    key_scores.sort(reverse=True)
    key = {"tonic": key_scores[0][1], "mode": key_scores[0][2], "confidence": round(max(0,min(1,key_scores[0][0])),3)}
    chords = []
    hop = 4096
    frame_times = librosa.frames_to_time(np.arange(chroma.shape[1]), sr=sr, hop_length=hop)
    # Agrupa em janelas de aproximadamente 1,5 s e escolhe o melhor acorde por correlação.
    window = max(1, int(1.5 * sr / hop))
    for start in range(0, chroma.shape[1], window):
        segment = np.mean(chroma[:, start:start+window], axis=1)
        if np.max(segment) < 1e-5: continue
        best = (-2, None)
        for root in range(12):
            for suffix, intervals in CHORD_TEMPLATES.items():
                template = np.zeros(12)
                template[(root + np.array(intervals)) % 12] = 1
                score = float(np.corrcoef(segment, template)[0,1])
                if np.isfinite(score) and score > best[0]:
                    best = (score, NOTES[root] + suffix)
        if best[1]:
            timestamp = float(frame_times[min(start, len(frame_times)-1)])
            if chords and chords[-1]["chord"] == best[1]:
                continue
            chords.append({"time_seconds": round(timestamp,2), "chord": best[1], "confidence": round(max(0,min(1,best[0])),3)})
    return key, chords

def run_pipeline(job_id: str, audio_path: Path):
    job = JOBS[job_id]
    out_dir = WORK_DIR / job_id
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        job.update(status="processing", progress=5, stage="Preparando áudio")
        y, sr = librosa.load(str(audio_path), sr=44100, mono=True)
        if len(y) < sr:
            raise ValueError("O áudio precisa ter pelo menos 1 segundo.")
        duration = float(librosa.get_duration(y=y, sr=sr))
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
        bpm = float(np.asarray(tempo).reshape(-1)[0])
        key, chords = estimate_harmony(y, sr)
        job.update(progress=25, stage="Separando instrumentos")
        command = ["python", "-m", "demucs", "--two-stems", "vocals", "-o", str(out_dir), str(audio_path)]
        proc = subprocess.run(command, capture_output=True, text=True, timeout=3600)
        if proc.returncode != 0:
            raise RuntimeError("Falha na separação Demucs: " + (proc.stderr[-1800:] or proc.stdout[-1800:]))
        stem_root = out_dir / "htdemucs"
        stems = []
        for folder in stem_root.glob("*"):
            if folder.is_dir():
                for stem in folder.glob("*.wav"):
                    stems.append({"name": stem.stem, "url": f"/files/{job_id}/htdemucs/{folder.name}/{stem.name}"})
        job.update(status="completed", progress=100, stage="Concluído", result={
            "duration_seconds": round(duration,2),
            "tempo_bpm": round(bpm,1),
            "beat_count": int(len(beat_frames)),
            "key": key,
            "chords": chords,
            "stems": stems,
            "transcription_status": "A transcrição nota a nota e a partitura ainda não estão conectadas nesta versão."
        })
    except Exception as exc:
        job.update(status="failed", progress=100, stage="Erro", error=str(exc)[:2000])
    finally:
        try: audio_path.unlink(missing_ok=True)
        except Exception: pass

@router.post("/analysis")
async def submit_analysis(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES and not (file.filename or "").lower().endswith((".mp3",".wav",".flac",".m4a",".ogg")):
        raise HTTPException(status_code=415, detail="Formato de áudio não suportado.")
    job_id = uuid.uuid4().hex
    suffix = Path(file.filename or "audio.wav").suffix or ".audio"
    audio_path = WORK_DIR / f"{job_id}{suffix}"
    size = 0
    with audio_path.open("wb") as dest:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_FILE_SIZE:
                audio_path.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="O arquivo excede 100 MB.")
            dest.write(chunk)
    if size == 0:
        audio_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="O arquivo está vazio.")
    JOBS[job_id] = {"id": job_id, "status": "queued", "progress": 0, "stage": "Na fila"}
    background_tasks.add_task(run_pipeline, job_id, audio_path)
    return {"job_id": job_id, "status": "queued"}

@router.get("/analysis/{job_id}")
async def get_analysis(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Análise não encontrada ou expirada.")
    return job
