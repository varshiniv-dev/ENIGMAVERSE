(function () {
  const MUTE_KEY = "enigmaverse_sound_muted";
  let ctx = null;
  let ambienceNodes = null;

  function getContext() {
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) ctx = new AudioCtx();
    }
    if (ctx && ctx.state === "suspended") {
      ctx.resume().catch(() => {});
    }
    return ctx;
  }

  function isMuted() {
    return localStorage.getItem(MUTE_KEY) === "true";
  }

  function setMuted(muted) {
    localStorage.setItem(MUTE_KEY, muted ? "true" : "false");
    if (muted) stopAmbience();
    updateSoundButtons();
  }

  function playTone(freq, duration, type = "sine", gainVal = 0.08, delay = 0) {
    if (isMuted()) return;
    const ac = getContext();
    if (!ac) return;

    const now = ac.currentTime + delay;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(gainVal, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  function startAmbience() {
    if (isMuted() || ambienceNodes) return;
    const ac = getContext();
    if (!ac) return;

    const master = ac.createGain();
    master.gain.setValueAtTime(0.018, ac.currentTime);
    master.connect(ac.destination);

    const osc1 = ac.createOscillator();
    osc1.type = "sine";
    osc1.frequency.setValueAtTime(65.41, ac.currentTime); // C2 noir sub-drone

    const osc2 = ac.createOscillator();
    osc2.type = "triangle";
    osc2.frequency.setValueAtTime(98.0, ac.currentTime); // G2 fifth

    const filter = ac.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(220, ac.currentTime);

    osc1.connect(filter);
    osc2.connect(filter);
    filter.connect(master);

    osc1.start();
    osc2.start();
    ambienceNodes = { osc1, osc2, master };
    updateAmbienceButtons(true);
  }

  function stopAmbience() {
    if (!ambienceNodes) return;
    try {
      ambienceNodes.osc1.stop();
      ambienceNodes.osc2.stop();
    } catch (_) {}
    ambienceNodes = null;
    updateAmbienceButtons(false);
  }

  function toggleAmbience() {
    if (ambienceNodes) {
      stopAmbience();
    } else {
      if (isMuted()) setMuted(false);
      startAmbience();
    }
  }

  function updateSoundButtons() {
    const muted = isMuted();
    document.querySelectorAll("[data-sound-toggle]").forEach((btn) => {
      btn.innerHTML = muted
        ? '<i class="bi bi-volume-mute-fill text-muted-noir"></i> <span class="d-none d-md-inline">Muted</span>'
        : '<i class="bi bi-volume-up-fill text-gold"></i> <span class="d-none d-md-inline">SFX On</span>';
    });
  }

  function updateAmbienceButtons(active) {
    document.querySelectorAll("[data-ambience-toggle]").forEach((btn) => {
      btn.innerHTML = active
        ? '<i class="bi bi-soundwave text-gold"></i> <span class="d-none d-md-inline">Noir Ambience: On</span>'
        : '<i class="bi bi-music-note-beamed text-muted-noir"></i> <span class="d-none d-md-inline">Ambience</span>';
    });
  }

  window.EnigmaAudio = {
    click() {
      playTone(520, 0.06, "triangle", 0.04);
    },
    hint() {
      playTone(587.33, 0.14, "sine", 0.07, 0);
      playTone(880.0, 0.22, "sine", 0.07, 0.1);
    },
    success() {
      playTone(523.25, 0.14, "triangle", 0.09, 0);
      playTone(659.25, 0.14, "triangle", 0.09, 0.1);
      playTone(783.99, 0.28, "triangle", 0.1, 0.2);
    },
    error() {
      playTone(220.0, 0.16, "sawtooth", 0.06, 0);
      playTone(174.61, 0.24, "sawtooth", 0.06, 0.12);
    },
    vaultUnseal() {
      [261.63, 329.63, 392.0, 523.25, 659.25].forEach((f, idx) => {
        playTone(f, 0.28, "triangle", 0.09, idx * 0.09);
      });
    },
    toggleMute() {
      setMuted(!isMuted());
    },
    toggleAmbience,
    isMuted,
  };

  document.addEventListener("DOMContentLoaded", () => {
    updateSoundButtons();
    updateAmbienceButtons(false);

    document.querySelectorAll("[data-sound-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => window.EnigmaAudio.toggleMute());
    });
    document.querySelectorAll("[data-ambience-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => window.EnigmaAudio.toggleAmbience());
    });
  });
})();