---
title: Transcrição Musical AI API
emoji: 🎼
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# Transcrição Musical AI

API de análise musical para o aplicativo web [Transcrição Musical AI](https://celsomartins251.github.io/transcricao-musical-ai/).

## API

- `GET /health` — verifica se o servidor está ativo.
- `POST /api/analysis` — envia um áudio para análise.
- `GET /api/analysis/{job_id}` — consulta o processamento.

O pipeline atual estima BPM, tonalidade e acordes e separa o áudio em quatro grupos com Demucs: voz, bateria, baixo e acompanhamento.

## Limitações importantes

- O Space gratuito usa CPU, portanto a separação pode ser demorada e sujeita a limites de uso/hibernação.
- A separação padrão do Demucs não isola cada instrumento individualmente.
- Transcrição nota a nota, partitura editável, MIDI e MusicXML ainda não estão implementados.
- Os trabalhos são mantidos em memória e podem ser perdidos quando o Space reinicia.

## Implantação

Este repositório inclui um `Dockerfile` na raiz para execução como Hugging Face Docker Space. O backend original em `backend/` e a configuração opcional do Render foram preservados.
