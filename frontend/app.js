const fileInput = document.querySelector("#audio-file");
const dropZone = document.querySelector("#drop-zone");
const fileName = document.querySelector("#file-name");
const audio = document.querySelector("#audio-preview");
const analyzeButton = document.querySelector("#analyze-button");
const status = document.querySelector("#status");

function loadFile(file) {
  if (!file) return;
  if (!file.type.startsWith("audio/")) {
    status.textContent = "Selecione um arquivo de áudio válido.";
    return;
  }
  if (audio.src) URL.revokeObjectURL(audio.src);
  audio.src = URL.createObjectURL(file);
  fileName.textContent = file.name;
  status.textContent = "Áudio carregado. A reprodução local está disponível.";
  analyzeButton.disabled = false;
}

fileInput.addEventListener("change", event => loadFile(event.target.files[0]));
["dragenter", "dragover"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault();
  dropZone.classList.add("dragging");
}));
["dragleave", "drop"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault();
  dropZone.classList.remove("dragging");
}));
dropZone.addEventListener("drop", event => loadFile(event.dataTransfer.files[0]));

analyzeButton.addEventListener("click", () => {
  status.textContent = "A interface está pronta, mas o servidor de IA ainda precisa ser conectado e configurado.";
});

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
