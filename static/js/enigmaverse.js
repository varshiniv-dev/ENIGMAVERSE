/* ENIGMAVERSE Client Engine: Web Audio, Intro Sequence, Puzzle Mechanics & API Bridge */

const EnigmaAudio = (() => {
  let ctx = null;
  let muted = localStorage.getItem("enigma_muted") === "true";

  function ensureCtx() {
    if (!ctx && (window.AudioContext || window.webkitAudioContext)) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (ctx && ctx.state === "suspended") {
      ctx.resume();
    }
    return ctx;
  }

  function playTone(freq, duration = 0.22, type = "sine", gainVal = 0.08) {
    if (muted) return;
    const audio = ensureCtx();
    if (!audio) return;
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, audio.currentTime);
    gain.gain.setValueAtTime(gainVal, audio.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.0001, audio.currentTime + duration);
    osc.connect(gain);
    gain.connect(audio.destination);
    osc.start();
    osc.stop(audio.currentTime + duration);
  }

  return {
    isMuted: () => muted,
    toggleMute: () => {
      muted = !muted;
      localStorage.setItem("enigma_muted", String(muted));
      if (!muted) playTone(523.25, 0.15);
      return muted;
    },
    success: () => {
      playTone(523.25, 0.18, "triangle", 0.1);
      setTimeout(() => playTone(659.25, 0.22, "triangle", 0.1), 110);
      setTimeout(() => playTone(783.99, 0.35, "triangle", 0.12), 220);
    },
    error: () => {
      playTone(196.0, 0.25, "sawtooth", 0.08);
      setTimeout(() => playTone(155.56, 0.32, "sawtooth", 0.08), 140);
    },
    click: () => playTone(440, 0.06, "sine", 0.04),
    playMorse: async (pattern) => {
      const audio = ensureCtx();
      if (!audio) return;
      const unit = 0.13;
      let t = audio.currentTime + 0.05;
      for (const ch of pattern) {
        if (ch === ".") {
          const osc = audio.createOscillator();
          const g = audio.createGain();
          osc.frequency.value = 680;
          g.gain.value = muted ? 0.02 : 0.12;
          osc.connect(g);
          g.connect(audio.destination);
          osc.start(t);
          osc.stop(t + unit);
          t += unit * 2;
        } else if (ch === "-") {
          const osc = audio.createOscillator();
          const g = audio.createGain();
          osc.frequency.value = 680;
          g.gain.value = muted ? 0.02 : 0.12;
          osc.connect(g);
          g.connect(audio.destination);
          osc.start(t);
          osc.stop(t + unit * 3);
          t += unit * 4;
        } else {
          t += unit * 2;
        }
      }
    },
  };
})();

function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute("content") : "";
}

function showNoirToast(message, variant = "gold") {
  const container = document.getElementById("noirToastContainer");
  if (!container) return;
  const el = document.createElement("div");
  const borderClass =
    variant === "success"
      ? "border-success"
      : variant === "danger"
      ? "border-danger"
      : "border-warning";
  el.className = `dossier-card p-3 mb-2 border ${borderClass}`;
  el.style.minWidth = "270px";
  el.innerHTML = `<div class="small font-mono-code text-gold mb-1">HQ TRANSMISSION</div><div class="small">${message}</div>`;
  container.appendChild(el);
  setTimeout(() => el.remove(), 4800);
}

/* Cinematic Intro Controller */
document.addEventListener("DOMContentLoaded", () => {
  const intro = document.getElementById("cinematicIntro");
  if (intro) {
    if (sessionStorage.getItem("enigma_intro_seen") === "1") {
      intro.classList.add("hidden-intro");
    } else {
      const typeTarget = document.getElementById("introTypewriter");
      const line = "DECRYPTING CLASSIFIED ARCHIVE // CLEARANCE LEVEL: OMEGA...";
      let i = 0;
      const timer = setInterval(() => {
        if (!typeTarget || i >= line.length) {
          clearInterval(timer);
          return;
        }
        typeTarget.textContent += line[i++];
      }, 32);

      const dismiss = () => {
        sessionStorage.setItem("enigma_intro_seen", "1");
        intro.classList.add("hidden-intro");
      };
      document.getElementById("enterUniverseBtn")?.addEventListener("click", () => {
        EnigmaAudio.success();
        dismiss();
      });
      document.getElementById("skipIntroBtn")?.addEventListener("click", dismiss);
    }
  }

  // Global Mute Toggle Sync
  const muteBtns = document.querySelectorAll(".js-sound-toggle");
  const syncMuteLabels = () => {
    muteBtns.forEach((btn) => {
      btn.innerHTML = EnigmaAudio.isMuted()
        ? '<i class="bi bi-volume-mute"></i> Audio Off'
        : '<i class="bi bi-volume-up"></i> Audio On';
    });
  };
  syncMuteLabels();
  muteBtns.forEach((btn) =>
    btn.addEventListener("click", () => {
      EnigmaAudio.toggleMute();
      syncMuteLabels();
    })
  );
});

/* Forensic Canvas Generator for Image Mystery Challenges (No answer stored in DOM attributes) */
function renderForensicScene(canvas, sceneId) {
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#090B10";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Subtle architectural grid lines
  ctx.strokeStyle = "#121621";
  ctx.lineWidth = 1;
  for (let x = 0; x < canvas.width; x += 28) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }
  for (let y = 0; y < canvas.height; y += 28) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }

  // Decoy surveillance metadata
  ctx.fillStyle = "#3B4254";
  ctx.font = "13px 'DM Mono', monospace";
  ctx.fillText("CAM-04 // SECTOR ARCHIVE // 02:14:09 UTC", 18, 26);

  // Very low-contrast hidden target revealed when brightness/contrast are boosted
  ctx.fillStyle = "#0E1118";
  if (sceneId === "pirate_plate_3") {
    ctx.font = "bold 36px 'DM Mono', monospace";
    ctx.fillText("2", 36, 74);
  } else {
    ctx.font = "bold 28px 'DM Mono', monospace";
    ctx.fillText("X94K", canvas.width - 115, canvas.height - 28);
  }
}