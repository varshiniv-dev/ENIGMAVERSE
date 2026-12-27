/* ENIGMAVERSE score: a live, looping soundtrack built in the browser.
   Calm groove plays through the session. A clue switches to a tense layer
   (drone, heartbeat, dissonant bells) and fades back. Nothing is downloaded. */
(function () {
  var KEY = "enigmaverse_music";
  var TEMPO = 104;
  var EIGHTH = 60 / TEMPO / 2;
  var ctx = null, master = null, calmBus = null, tenseBus = null;
  var started = false, timer = null, nextTime = 0, step = 0;
  var tenseNodes = [], tenseTimer = null, backTimer = null, mode = "calm";
  var enabled = localStorage.getItem(KEY) !== "off";
  var noiseBuf = null;

  function hz(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  function ensure() {
    if (ctx || !(window.AudioContext || window.webkitAudioContext)) return ctx;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain();
    master.gain.value = 0.9;
    master.connect(ctx.destination);
    calmBus = ctx.createGain(); calmBus.gain.value = 1; calmBus.connect(master);
    tenseBus = ctx.createGain(); tenseBus.gain.value = 0; tenseBus.connect(master);
    var len = ctx.sampleRate * 0.25;
    noiseBuf = ctx.createBuffer(1, len, ctx.sampleRate);
    var d = noiseBuf.getChannelData(0);
    for (var i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    return ctx;
  }

  function tone(bus, type, freq, t, dur, vol, endFreq) {
    var o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (endFreq) o.frequency.exponentialRampToValueAtTime(endFreq, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(bus);
    o.start(t); o.stop(t + dur + 0.05);
  }

  function hat(bus, t, vol) {
    var s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noiseBuf; f.type = "highpass"; f.frequency.value = 7000;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
    s.connect(f); f.connect(g); g.connect(bus);
    s.start(t); s.stop(t + 0.06);
  }

  // Calm groove: Am - F - C - G, eighth-note arpeggio, bass on the pulse, light hats.
  var CHORDS = [
    { root: 45, notes: [57, 60, 64, 69] },
    { root: 41, notes: [53, 57, 60, 65] },
    { root: 48, notes: [48, 52, 55, 60] },
    { root: 43, notes: [55, 59, 62, 67] }
  ];
  var PATTERN = [0, 1, 2, 3, 2, 1, 2, 1];

  function scheduleCalm() {
    while (nextTime < ctx.currentTime + 0.2) {
      var bar = Math.floor(step / 8) % CHORDS.length;
      var idx = step % 8;
      var chord = CHORDS[bar];
      tone(calmBus, "triangle", hz(chord.notes[PATTERN[idx]]), nextTime, EIGHTH * 1.6, 0.05);
      if (idx === 0 || idx === 4) tone(calmBus, "sine", hz(chord.root), nextTime, EIGHTH * 3.2, 0.16);
      if (idx % 2 === 1) hat(calmBus, nextTime, 0.035);
      nextTime += EIGHTH;
      step++;
    }
  }

  function tick() {
    if (!ctx || !started) return;
    if (mode === "calm") scheduleCalm();
  }

  // Tense layer: a low detuned drone, a heartbeat and bells that clash with it.
  function startTense() {
    ensure();
    stopTense();
    [38, 45].forEach(function (m) {
      [-7, 7].forEach(function (cents) {
        var o = ctx.createOscillator(), f = ctx.createBiquadFilter(), g = ctx.createGain();
        o.type = "sawtooth"; o.frequency.value = hz(m); o.detune.value = cents;
        f.type = "lowpass"; f.frequency.value = 320; f.Q.value = 4;
        g.gain.value = 0.035;
        o.connect(f); f.connect(g); g.connect(tenseBus);
        o.start(); tenseNodes.push(o);
      });
    });
    tenseTimer = setInterval(function () {
      var t = ctx.currentTime;
      tone(tenseBus, "sine", 58, t, 0.22, 0.4, 34);
      tone(tenseBus, "sine", 58, t + 0.28, 0.16, 0.22, 34);
    }, 900);
    backTimer = setInterval(function () {
      if (!ctx) return;
      var t = ctx.currentTime;
      if (Math.random() < 0.7) tone(tenseBus, "sine", hz(70 + Math.floor(Math.random() * 3)), t, 2.4, 0.05);
    }, 2400);
  }

  function stopTense() {
    tenseNodes.forEach(function (o) { try { o.stop(); } catch (e) {} });
    tenseNodes = [];
    clearInterval(tenseTimer); clearInterval(backTimer);
    tenseTimer = null; backTimer = null;
  }

  function fadeTo(next) {
    if (!ctx) return;
    mode = next;
    var t = ctx.currentTime;
    calmBus.gain.cancelScheduledValues(t);
    tenseBus.gain.cancelScheduledValues(t);
    calmBus.gain.setTargetAtTime(next === "calm" ? 1 : 0, t, 0.35);
    tenseBus.gain.setTargetAtTime(next === "tense" ? 1 : 0, t, 0.35);
    if (next === "tense") startTense(); else setTimeout(function () { if (mode === "calm") stopTense(); }, 1500);
  }

  function begin() {
    ensure();
    if (!ctx || started) return;
    ctx.resume();
    started = true;
    nextTime = ctx.currentTime + 0.1;
    timer = setInterval(tick, 25);
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = null; started = false;
    stopTense();
    if (ctx) { calmBus.gain.setTargetAtTime(0, ctx.currentTime, 0.2); tenseBus.gain.setTargetAtTime(0, ctx.currentTime, 0.2); }
    mode = "calm";
  }

  function setEnabled(on) {
    enabled = on;
    localStorage.setItem(KEY, on ? "on" : "off");
    if (on) { begin(); if (ctx) { calmBus.gain.setTargetAtTime(1, ctx.currentTime, 0.3); } }
    else stop();
    paintButtons();
  }

  function paintButtons() {
    document.querySelectorAll("[data-ambience-toggle]").forEach(function (btn) {
      btn.innerHTML = enabled
        ? '<i class="bi bi-music-note-beamed text-gold"></i> <span class="d-none d-md-inline">Music On</span>'
        : '<i class="bi bi-music-note text-muted-noir"></i> <span class="d-none d-md-inline">Music Off</span>';
    });
  }

  // Creepy sting: when something is found, the tense layer plays for a few seconds, then the groove returns.
  function sting(kind) {
    if (!enabled) return;
    begin(); ensure();
    var t = ctx.currentTime;
    if (kind === "clue") {
      tone(master, "sine", 1100, t, 1.4, 0.08, 260);
      tone(master, "sawtooth", hz(65), t + 0.1, 1.2, 0.05, hz(52));
      tone(master, "sine", hz(70), t + 0.55, 1.6, 0.05);
      tense(7000);
    } else if (kind === "wrong") {
      tone(master, "sine", 110, t, 0.5, 0.35, 38);
      tone(master, "sawtooth", hz(56), t, 0.8, 0.06);
      tone(master, "sawtooth", hz(57), t, 0.8, 0.06);
      tense(4000);
    } else if (kind === "win") {
      [60, 64, 67, 72].forEach(function (m, i) { tone(master, "triangle", hz(m), t + i * 0.12, 0.5, 0.1); });
      setTimeout(function () { if (enabled) fadeTo("calm"); }, 1200);
    }
  }

  var backTimerTense = null;
  function tense(ms) {
    if (!enabled) return;
    begin(); ensure();
    fadeTo("tense");
    clearTimeout(backTimerTense);
    backTimerTense = setTimeout(function () { fadeTo("calm"); }, ms);
  }

  window.Score = {
    start: function () { if (enabled) begin(); },
    toggle: function () { setEnabled(!enabled); },
    isOn: function () { return enabled; },
    sting: sting,
    tense: tense
  };

  // Browsers only allow sound after a click or key press, so the music starts on the first one.
  function firstGesture() {
    document.removeEventListener("pointerdown", firstGesture);
    document.removeEventListener("keydown", firstGesture);
    if (enabled) begin();
  }
  document.addEventListener("pointerdown", firstGesture);
  document.addEventListener("keydown", firstGesture);

  document.addEventListener("click", function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-ambience-toggle]") : null;
    if (btn) setEnabled(!enabled);
  });
  document.addEventListener("DOMContentLoaded", paintButtons);
})();
