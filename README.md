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

## Hospedagem e custos

O Dockerfile da raiz prepara o projeto para um Hugging Face Docker Space. **Atenção: a documentação atual do Hugging Face informa que Spaces Docker/Gradio com CPU Basic exigem assinatura PRO para contas pessoais; o hardware CPU Basic não tem cobrança por hora, mas a criação do Space não é liberada em conta gratuita comum.** A opção gratuita para contas pessoais elegíveis é limitada a Spaces Gradio com ZeroGPU, o que exige adaptar o pipeline para Gradio e execução GPU. Consulte os requisitos atuais antes de criar qualquer serviço.

Documentação oficial: https://huggingface.co/docs/hub/spaces-overview

## Limitações importantes

- A API atual usa CPU por padrão; a separação pode ser demorada.
- A separação padrão do Demucs não isola cada instrumento individualmente.
- Transcrição nota a nota, partitura editável, MIDI e MusicXML ainda não estão implementados.
- Os trabalhos são mantidos em memória e podem ser perdidos quando o servidor reinicia.

## Frontend

Publicado pelo GitHub Pages:
https://celsomartins251.github.io/transcricao-musical-ai/

## Outras opções

O Blueprint opcional do Render está em `render.yaml`. O plano gratuito do Render tem memória limitada e não é adequado para garantir a execução confiável do Demucs. Revise preços e limites antes de criar um serviço.

## Executar localmente

Na pasta `backend/`:

```bash
docker build -t transcricao-musical-ai .
docker run --rm -p 8000:8000 transcricao-musical-ai
```

API local: `http://localhost:8000`
Saúde: `GET /health`

## Estrutura

- `frontend/`: PWA HTML/CSS/JavaScript.
- `backend/app/`: FastAPI e pipeline Demucs/librosa.
- `Dockerfile`: imagem para ambientes Docker que aceitem esse tipo de serviço.
- `render.yaml`: blueprint opcional do Render.
