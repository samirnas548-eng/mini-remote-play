const panel = document.getElementById("connectPanel");
const offerInput = document.getElementById("offerUrl");
const startBtn = document.getElementById("startBtn");
const video = document.getElementById("screen");
let dc = null;

const savedUrl = localStorage.getItem("mini_offer_url");
offerInput.value =
  savedUrl ||
  (location.protocol.startsWith("http") && location.port === "8080"
    ? "/offer"
    : "");

startBtn.onclick = async () => {
  const endpoint = offerInput.value.trim();
  if (!endpoint) return;
  localStorage.setItem("mini_offer_url", endpoint);

  panel.style.display = "none";
  const pc = new RTCPeerConnection();
  dc = pc.createDataChannel("input", { ordered: false, maxRetransmits: 0 });

  pc.addTransceiver("video", { direction: "recvonly" });
  pc.ontrack = (event) => {
    video.srcObject = event.streams[0];
  };

  const offer = await pc.createOffer();
  await pc.setLocalDescription(offer);

  const res = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sdp: pc.localDescription.sdp,
      type: pc.localDescription.type,
    }),
  });

  const answer = await res.json();
  await pc.setRemoteDescription(answer);
};

document.querySelectorAll("[data-btn]").forEach((el) => {
  const send = (pressed) => {
    if (dc && dc.readyState === "open") {
      dc.send(JSON.stringify({ type: "btn", name: el.dataset.btn, pressed }));
    }
  };
  el.addEventListener("touchstart", (e) => {
    e.preventDefault();
    send(true);
  });
  el.addEventListener("touchend", (e) => {
    e.preventDefault();
    send(false);
  });
});
