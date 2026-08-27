async function startCam() {
  const video = document.getElementById("cam");
  if (!video) return;
  const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
  video.srcObject = stream;
  await video.play();
}

function grabBlob() {
  const video = document.getElementById("cam");
  const canvas = document.getElementById("shot");
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  canvas.getContext("2d").drawImage(video, 0, 0);
  return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.9));
}

let busy = false;
let timer = null;

async function sendFace() {
  if (busy) return;
  busy = true;
  const status = document.getElementById("status");
  status.textContent = "Analizando…";
  try {
    const blob = await grabBlob();
    const data = new FormData();
    data.append("image", blob, "face.jpg");
    const res = await fetch(window.GYMFIT_FACE.url, {
      method: "POST",
      headers: { "X-CSRFToken": window.GYMFIT_FACE.csrf },
      body: data,
    });
    const json = await res.json().catch(() => ({ ok: false, error: "Error de servidor" }));
    if (!json.ok) {
      status.textContent = json.error || "No reconocido";
      return;
    }
    if (timer) clearInterval(timer);
    status.textContent = json.message || (json.user ? `Hola ${json.user.name}` : "Listo");
    const next = json.redirect || window.GYMFIT_FACE.redirect;
    if (next) setTimeout(() => { window.location.href = next; }, 700);
  } finally {
    busy = false;
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  try {
    await startCam();
  } catch (err) {
    const status = document.getElementById("status");
    if (status) status.textContent = "No se pudo abrir la cámara. Revisa permisos del navegador.";
    return;
  }
  const btn = document.getElementById("capture");
  if (btn) btn.addEventListener("click", sendFace);
  if (window.GYMFIT_FACE.auto) {
    timer = setInterval(sendFace, 5000);
  }
});
