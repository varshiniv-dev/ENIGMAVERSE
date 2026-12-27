/* ENIGMAVERSE score v2.
   The music is rendered once as a long loop and played by the audio engine itself,
   so timers and busy pages cannot interrupt it. The playback position is remembered
   for the session, so the song carries on from the same place on the next page.
   A clue switches to a tense loop (drone, heartbeat, dissonant bells) and back. */
(function () {
  var KEY = "enigmaverse_music";
  var T0_KEY = "enigmaverse_music_t0";
  var TENSE_KEY = "enigmaverse_tense_until";
  var BPM = 100;
  var EIGHTH = 60 / BPM / 2;
  var CALM_BARS = 16;
  var CALM_SECONDS = CALM_BARS * 8 * EIGHTH;   // 38.4 s
  var TENSE_SECONDS = 8;

  var CHORDS = [
    { root: 45, notes: [57, 60, 64, 69] },   // Am
    { root: 41, notes: [53, 57, 60, 65] },   // F
    { root: 48, notes: [48, 52, 55, 60] },   // C
    { root: 43, notes: [55, 59, 62, 67] }    // G
  ];
  var PATTERN = [0, 1, 2, 3, 2, 1, 2, 1];

  var ctx = null, master = null, calmGain = null, tenseGain = null;
  var calmBuf = null, tenseBuf = null, calmSrc = null, tenseSrc = null;
  var started = false, starting = false, backTimer = null;
  var enabled = localStorage.getItem(KEY) !== "off";
  var mode = "calm";

  function hz(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  function addTone(c, dest, type, freq, t, dur, vol, endFreq) {
    var o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (endFreq) o.frequency.exponentialRampToValueAtTime(endFreq, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dest);
    o.start(t); o.stop(t + dur + 0.05);
  }

  function noiseBuffer(c) {
    var len = Math.floor(c.sampleRate * 0.25);
    var b = c.createBuffer(1, len, c.sampleRate);
    var d = b.getChannelData(0);
    for (var i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    return b;
  }

  function addHat(c, dest, t, vol, noise) {
    var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = noise; f.type = "highpass"; f.frequency.value = 7000;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
    s.connect(f); f.connect(g); g.connect(dest);
    s.start(t); s.stop(t + 0.06);
  }

  function renderCalm(sr) {
    var c = new OfflineAudioContext(2, Math.ceil(sr * CALM_SECONDS), sr);
    var noise = noiseBuffer(c);
    for (var i = 0; i < CALM_BARS * 8; i++) {
      var t = i * EIGHTH;
      var chord = CHORDS[Math.floor(i / 8) % CHORDS.length];
      var idx = i % 8;
      addTone(c, c.destination, "triangle", hz(chord.notes[PATTERN[idx]]), t, EIGHTH * 1.6, 0.05);
      if (idx === 0 || idx === 4) addTone(c, c.destination, "sine", hz(chord.root), t, EIGHTH * 3.2, 0.16);
      if (idx % 2 === 1) addHat(c, c.destination, t, 0.035, noise);
    }
    return c.startRendering();
  }

  function renderTense(sr) {
    var c = new OfflineAudioContext(2, Math.ceil(sr * TENSE_SECONDS), sr);
    var fade = 0.5;
    [38, 45].forEach(function (m) {
      [-7, 7].forEach(function (cents) {
        var o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain();
        o.type = "sawtooth"; o.frequency.value = hz(m); o.detune.value = cents;
        f.type = "lowpass"; f.frequency.value = 320; f.Q.value = 4;
        g.gain.setValueAtTime(0, 0);
        g.gain.linearRampToValueAtTime(0.035, fade);
        g.gain.setValueAtTime(0.035, TENSE_SECONDS - fade);
        g.gain.linearRampToValueAtTime(0, TENSE_SECONDS);
        o.connect(f); f.connect(g); g.connect(c.destination);
        o.start(0); o.stop(TENSE_SECONDS);
      });
    });
    for (var beat = 0; beat < TENSE_SECONDS; beat++) {
      addTone(c, c.destination, "sine", 58, beat, 0.22, 0.4, 34);
      addTone(c, c.destination, "sine", 58, beat + 0.28, 0.16, 0.22, 34);
    }
    [1.3, 3.4, 5.1, 6.9].forEach(function (t, i) {
      addTone(c, c.destination, "sine", hz(70 + (i % 2)), t, 2.2, 0.05);
    });
    return c.startRendering();
  }

  function ensureCtx() {
    if (ctx || !(window.AudioContext || window.webkitAudioContext)) return ctx;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain();
    master.gain.value = enabled ? 0.9 : 0;
    master.connect(ctx.destination);
    calmGain = ctx.createGain(); calmGain.gain.value = 1; calmGain.connect(master);
    tenseGain = ctx.createGain(); tenseGain.gain.value = 0; tenseGain.connect(master);
    return ctx;
  }

  function sessionNow() { return Date.now(); }

  function startLoops() {
    var t0 = parseFloat(sessionStorage.getItem(T0_KEY));
    if (!t0) { t0 = sessionNow(); sessionStorage.setItem(T0_KEY, String(t0)); }
    var elapsed = (sessionNow() - t0) / 1000;

    calmSrc = ctx.createBufferSource();
    calmSrc.buffer = calmBuf; calmSrc.loop = true;
    calmSrc.connect(calmGain);
    calmSrc.start(0, elapsed % CALM_SECONDS);

    tenseSrc = ctx.createBufferSource();
    tenseSrc.buffer = tenseBuf; tenseSrc.loop = true;
    tenseSrc.connect(tenseGain);
    tenseSrc.start(0, elapsed % TENSE_SECONDS);

    started = true;
    var until = parseFloat(sessionStorage.getItem(TENSE_KEY) || "0");
    if (until > sessionNow()) {
      setMode("tense");
      backTimer = setTimeout(function () { setMode("calm"); }, until - sessionNow());
    }
  }

  function begin() {
    if (started || starting || !enabled) return;
    var c = ensureCtx();
    if (!c) return;
    starting = true;
    var go = function () {
      Promise.all([renderCalm(c.sampleRate), renderTense(c.sampleRate)]).then(function (bufs) {
        calmBuf = bufs[0]; tenseBuf = bufs[1];
        startLoops();
        starting = false;
      });
    };
    c.resume().then(go).catch(function () { starting = false; });
  }

  function setMode(next) {
    mode = next;
    if (!ctx) return;
    var t = ctx.currentTime;
    calmGain.gain.cancelScheduledValues(t);
    tenseGain.gain.cancelScheduledValues(t);
    calmGain.gain.setTargetAtTime(next === "calm" ? 1 : 0, t, 0.4);
    tenseGain.gain.setTargetAtTime(next === "tense" ? 1 : 0, t, 0.4);
  }

  function tense(ms) {
    if (!enabled) return;
    begin();
    sessionStorage.setItem(TENSE_KEY, String(sessionNow() + ms));
    setMode("tense");
    clearTimeout(backTimer);
    backTimer = setTimeout(function () { setMode("calm"); }, ms);
  }

  function setEnabled(on) {
    enabled = on;
    localStorage.setItem(KEY, on ? "on" : "off");
    if (ctx) master.gain.setTargetAtTime(on ? 0.9 : 0, ctx.currentTime, 0.2);
    if (on) begin();
    paintButtons();
  }

  function paintButtons() {
    document.querySelectorAll("[data-ambience-toggle]").forEach(function (btn) {
      btn.innerHTML = enabled
        ? '<i class="bi bi-music-note-beamed text-gold"></i> <span class="d-none d-md-inline">Music On</span>'
        : '<i class="bi bi-music-note text-muted-noir"></i> <span class="d-none d-md-inline">Music Off</span>';
    });
  }

  function sting(kind) {
    if (!enabled) return;
    begin();
    var c = ensureCtx();
    if (!c) return;
    var t = c.currentTime;
    if (kind === "clue") {
      addTone(c, master, "sine", 1100, t, 1.4, 0.08, 260);
      addTone(c, master, "sawtooth", hz(65), t + 0.1, 1.2, 0.05, hz(52));
      addTone(c, master, "sine", hz(70), t + 0.55, 1.6, 0.05);
      tense(7000);
    } else if (kind === "wrong") {
      addTone(c, master, "sine", 110, t, 0.5, 0.35, 38);
      addTone(c, master, "sawtooth", hz(56), t, 0.8, 0.06);
      addTone(c, master, "sawtooth", hz(57), t, 0.8, 0.06);
      tense(4000);
    } else if (kind === "win") {
      [60, 64, 67, 72].forEach(function (m, i) { addTone(c, master, "triangle", hz(m), t + i * 0.12, 0.5, 0.1); });
      setTimeout(function () { setMode("calm"); }, 1200);
    }
  }

  window.Score = {
    start: function () { begin(); },
    toggle: function () { setEnabled(!enabled); },
    isOn: function () { return enabled; },
    sting: sting,
    tense: tense,
    status: function () { return { started: started, mode: mode, enabled: enabled, sessionPosition: sessionStorage.getItem(T0_KEY) ? 'set' : 'unset' }; }
  };

  // Browsers only allow sound after a click or key press. Try at once, then on the first gesture.
  function firstGesture() {
    document.removeEventListener("pointerdown", firstGesture);
    document.removeEventListener("keydown", firstGesture);
    begin();
  }
  document.addEventListener("pointerdown", firstGesture);
  document.addEventListener("keydown", firstGesture);

  document.addEventListener("click", function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-ambience-toggle]") : null;
    if (btn) setEnabled(!enabled);
  });
  document.addEventListener("DOMContentLoaded", function () { paintButtons(); begin(); });
})();
