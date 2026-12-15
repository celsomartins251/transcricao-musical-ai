# Transcrição Musical AI

Aplicativo web independente para análise de gravações musicais, com interface PWA e API Python.

## Funcionalidades implementadas no código

- Upload de arquivos de áudio de até 100 MB e reprodução local.
- API assíncrona com consulta de progresso.
- Separação em quatro grupos de áudio pelo Demucs: voz, bateria, baixo e acompanhamento.
- Estimativa de BPM, tonalidade e acordes por cromagrama.
- Download dos stems WAV.
- Interface responsiva com verificação de conexão do servidor.

As estimativas de harmonia são automáticas e podem exigir revisão. A separação padrão do Demucs gera quatro grupos, não faixas isoladas de cada instrumento individual.

## Limitações desta versão

Transcrição nota a nota de cada instrumento, partitura editável, MIDI e MusicXML ainda não estão implementados. O sistema não exibe resultados fictícios dessas funções.

## Frontend

Publicado pelo GitHub Pages:
https://celsomartins251.github.io/transcricao-musical-ai/

## Publicar o backend

O GitHub Pages hospeda apenas os arquivos estáticos. A análise de áudio exige um servidor Python/Docker.

Há um Blueprint preparado em `render.yaml`. Ele está configurado para o plano Standard (1 CPU, 2 GB RAM), atualmente listado pelo Render por US$ 25/mês. A criação não é automática: é necessário revisar e aprovar no painel do Render. O plano gratuito (512 MB) não é adequado para executar Demucs de forma confiável.

[Deploy to Render](https://render.com/deploy?repo=https://github.com/celsomartins251/transcricao-musical-ai)

Depois da implantação:
1. Aguarde o serviço ficar disponível.
2. Copie a URL HTTPS terminada em `.onrender.com`.
3. Abra o frontend, cole a URL no campo "Endereço do servidor de análise".
4. Toque em "Testar conexão". Quando aparecer "API disponível", carregue o áudio e inicie a análise.

A primeira análise pode demorar porque o Demucs precisa baixar os pesos do modelo. Arquivos são processados temporariamente no servidor; os trabalhos em andamento ficam em memória e são perdidos se o serviço reiniciar.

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
- `render.yaml`: blueprint de publicação do backend.
