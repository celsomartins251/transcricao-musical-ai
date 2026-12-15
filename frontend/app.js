const fileInput = document.querySelector("#audio-file");
const dropZone = document.querySelector("#drop-zone");
const fileName = document.querySelector("#file-name");
const audio = document.querySelector("#audio-preview");
const analyzeButton = document.querySelector("#analyze-button");
const status = document.querySelector("#status");
const apiInput = document.querySelector("#api-url");
const results = document.querySelector("#analysis-results");
const checkApiButton = document.querySelector("#check-api");
const apiStatus = document.querySelector("#api-status");
let selectedFile = null;
let currentObjectUrl = null;

apiInput.value = localStorage.getItem("transcricao_api_url") || "";
apiInput.addEventListener("input", () => {
  localStorage.setItem("transcricao_api_url", apiInput.value.trim().replace(/\/$/, ""));
  updateButton();
});

async function checkApi() {
  const base = (apiInput.value.trim().endsWith("/") ? apiInput.value.trim().slice(0, -1) : apiInput.value.trim());
  if (!(base.startsWith("https://") || base.startsWith("http://")) ) { apiStatus.textContent = "Informe uma URL HTTPS válida."; return; }
  apiStatus.textContent = "Verificando servidor…";
  checkApiButton.disabled = true;
  try {
    const response = await fetch(base + "/health", {method:"GET"});
    if (!response.ok) throw new Error("HTTP " + response.status);
    const data = await response.json();
    apiStatus.textContent = data.status === "ok" ? "Conectado — API disponível" : "Resposta inesperada do servidor";
  } catch (error) { apiStatus.textContent = "Não foi possível conectar: " + error.message; }
  finally { checkApiButton.disabled = false; }
}
checkApiButton.addEventListener("click", checkApi);
function updateButton() {
  analyzeButton.disabled = !(selectedFile && apiInput.value.trim());
}
function loadFile(file) {
  if (!file) return;
  if (!file.type.startsWith("audio/") && !/\.(mp3|wav|flac|m4a|ogg|aac)$/i.test(file.name)) {
    status.textContent = "Selecione um arquivo de áudio válido.";
    return;
  }
  if (file.size > 100 * 1024 * 1024) {
    status.textContent = "O arquivo excede o limite de 100 MB.";
    return;
  }
  selectedFile = file;
  if (currentObjectUrl) URL.revokeObjectURL(currentObjectUrl);
  currentObjectUrl = URL.createObjectURL(file);
  audio.src = currentObjectUrl;
  fileName.textContent = file.name;
  status.textContent = "Áudio carregado. Configure o servidor para iniciar a análise.";
  results.hidden = true;
  updateButton();
}
fileInput.addEventListener("change", event => loadFile(event.target.files[0]));
["dragenter", "dragover"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault(); dropZone.classList.add("dragging");
}));
["dragleave", "drop"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault(); dropZone.classList.remove("dragging");
}));
dropZone.addEventListener("drop", event => loadFile(event.dataTransfer.files[0]));

function setBusy(busy) {
  analyzeButton.disabled = busy || !(selectedFile && apiInput.value.trim());
  analyzeButton.textContent = busy ? "Analisando…" : "Iniciar análise →";
}
function addText(parent, tag, value, className) {
  const node = document.createElement(tag);
  node.textContent = value;
  if (className) node.className = className;
  parent.appendChild(node);
  return node;
}
function renderResults(data, base) {
  results.replaceChildren();
  results.hidden = false;
  addText(results, "h3", "Resultado da análise");
  const summary = document.createElement("div");
  summary.className = "result-grid";
  addText(summary, "div", "Duração: " + data.duration_seconds + " s");
  addText(summary, "div", "Andamento estimado: " + data.tempo_bpm + " BPM");
  addText(summary, "div", "Tonalidade provável: " + data.key.tonic + " " + (data.key.mode === "major" ? "maior" : "menor"));
  results.appendChild(summary);
  addText(results, "h4", "Acordes estimados");
  const chordLine = data.chords.map(c => Math.floor(c.time_seconds/60)+":"+String(Math.floor(c.time_seconds%60)).padStart(2,"0")+" "+c.chord).join("  ·  ");
  addText(results, "p", chordLine || "Não foi possível estimar acordes com confiança.");
  addText(results, "h4", "Áudios separados");
  (data.stems || []).forEach(stem => {
    const row = document.createElement("div");
    row.className = "stem-row";
    addText(row, "strong", stem.name);
    const link = document.createElement("a");
    link.href = base + stem.url;
    link.textContent = "Baixar WAV";
    link.target = "_blank";
    link.rel = "noopener";
    row.appendChild(link);
    results.appendChild(row);
  });
  addText(results, "p", data.transcription_status || "A transcrição nota a nota será adicionada em uma etapa seguinte.", "result-note");
  addText(results, "p", "Acordes e tonalidade são estimativas automáticas e precisam de conferência musical.", "result-note");
}
async function startAnalysis() {
  const base = apiInput.value.trim().replace(/\/$/, "");
  if (!/^https?:\/\//i.test(base)) {
    status.textContent = "Informe o endereço completo do servidor, começando com https://.";
    return;
  }
  setBusy(true);
  results.hidden = true;
  status.textContent = "Enviando áudio ao servidor…";
  try {
    const form = new FormData();
    form.append("file", selectedFile);
    const response = await fetch(base + "/api/analysis", {method:"POST", body:form});
    if (!response.ok) throw new Error("Servidor respondeu " + response.status + ": " + (await response.text()).slice(0,300));
    const accepted = await response.json();
    if (!accepted.job_id) throw new Error("O servidor não retornou o identificador da análise.");
    let finished = false;
    while (!finished) {
      await new Promise(resolve => setTimeout(resolve, 2500));
      const poll = await fetch(base + "/api/analysis/" + encodeURIComponent(accepted.job_id));
      if (!poll.ok) throw new Error("Não foi possível consultar o andamento da análise ("+poll.status+").");
      const job = await poll.json();
      status.textContent = (job.stage || "Processando") + (job.progress != null ? " — " + job.progress + "%" : "");
      if (job.status === "completed") {
        renderResults(job.result, base);
        status.textContent = "Análise concluída.";
        finished = true;
      } else if (job.status === "failed") {
        throw new Error(job.error || "Falha durante a análise.");
      }
    }
  } catch (error) {
    status.textContent = "Não foi possível concluir: " + error.message;
  } finally {
    setBusy(false);
  }
}
analyzeButton.addEventListener("click", startAnalysis);

document.querySelectorAll("[data-view]").forEach(button => {
  button.addEventListener("click", () => {
    document.querySelectorAll("[data-view]").forEach(item => item.classList.remove("active"));
    button.classList.add("active");
    document.querySelectorAll(".view").forEach(view => view.hidden = view.id !== button.dataset.view);
  });
});
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {}));
}
updateButton();
