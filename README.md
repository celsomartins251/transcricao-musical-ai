# Transcrição Musical AI

Aplicativo web independente para análise de gravações musicais, com interface PWA e API Python.

## O que está implementado nesta versão

- Upload de arquivos de áudio de até 100 MB.
- Reprodução local antes do envio.
- API assíncrona com consulta de progresso.
- Separação de áudio em quatro stems pelo Demucs: voz, bateria, baixo e acompanhamento ("other").
- Estimativa de andamento (BPM), tonalidade e acordes por análise de cromagrama.
- Download dos stems WAV gerados.
- Interface responsiva e configuração do endereço da API pelo próprio aplicativo.

As estimativas harmônicas são automáticas e podem exigir correção manual. O Demucs separa quatro grupos de fontes, não isola individualmente todos os instrumentos de uma mixagem.

## Limitações explícitas

A transcrição nota a nota de cada instrumento, partitura editável, MIDI e MusicXML ainda não estão implementados. Não são exibidos resultados fictícios para essas funções. O próximo módulo de desenvolvimento é a transcrição polifônica por stem e a edição musical.

## Publicação

### Frontend
O frontend é publicado pelo GitHub Pages:
https://celsomartins251.github.io/transcricao-musical-ai/

### Backend
O GitHub Pages hospeda apenas arquivos estáticos. Para processar áudio, publique a pasta `backend/` em um serviço que execute Docker e aceite processamento de áudio. Existe um blueprint em `render.yaml`.

Após publicar a API:
1. Copie a URL HTTPS do serviço.
2. Abra o aplicativo.
3. Cole a URL no campo "Endereço do servidor de análise".
4. Selecione um áudio e toque em "Iniciar análise".

A primeira execução do Demucs baixa os pesos do modelo e pode demorar. O serviço precisa ter memória e CPU suficientes; instâncias gratuitas com memória limitada podem encerrar o processamento.

## Execução local do backend

Na pasta `backend/`:

```bash
docker build -t transcricao-musical-ai .
docker run --rm -p 8000:8000 transcricao-musical-ai
```

API: `http://localhost:8000`
Verificação: `GET /health`

## Estrutura

- `frontend/`: PWA HTML/CSS/JavaScript.
- `backend/app/`: API FastAPI e pipeline de análise.
- `render.yaml`: configuração inicial de publicação do backend.
