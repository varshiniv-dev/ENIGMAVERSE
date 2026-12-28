/* ENIGMAVERSE Cinematic Score v3 — Soft Dark Jazz, Felt Piano & Velvet Strings.
   - Zero percussion, zero hammering, zero harsh oscillators.
   - Never autoplays before explicit user interaction.
   - Includes play/pause, volume control, mute, and saved preference. */
(function () {
  var KEY_ON = "enigmaverse_music";
  var KEY_VOL = "enigmaverse_music_vol";
  var KEY_MUTED = "enigmaverse_music_muted";

  var LOOP_SECONDS = 48; // 8 lush slow chords x 6s each
  var CHORDS = [
    { bass: 38, notes: [53, 57, 60, 64, 67] }, // Dm9
    { bass: 43, notes: [53, 58, 62, 65, 69] }, // Gm9
    { bass: 40, notes: [52, 55, 58, 62, 67] }, // Em7b5 (add9)
    { bass: 45, notes: [55, 61, 64, 69, 72] }, // A7alt soft
    { bass: 46, notes: [53, 58, 62, 65, 69] }, // Bbmaj9
    { bass: 43, notes: [53, 58, 62, 65] },     // Gm7
    { bass: 45, notes: [55, 57, 62, 64] },     // A7sus4
    { bass: 38, notes: [50, 57, 60, 64, 69] }  // Dm9 resolve
  ];

  // Sparse, gentle felt-piano top-line notes (offset inside each 6s bar, midi note, duration)
  var MELODY = [
    [[0.4, 72, 2.8], [3.6, 69, 2.2]],
    [[0.9, 69, 2.4], [3.2, 65, 2.6]],
    [[0.5, 67, 2.6], [3.8, 62, 2.2]],
    [[0.6, 64, 3.0], [4.1, 61, 1.8]],
    [[0.5, 69, 2.6], [3.4, 72, 2.5]],
    [[0.8, 65, 2.8], [3.9, 62, 2.0]],
    [[0.4, 64, 3.2]],
    [[0.6, 67, 2.2], [2.9, 64, 3.0]]
  ];

  var ctx = null, master = null, reverb = null, loopSrc = null, loopBuf = null;
  var started = false, rendering = false;
  var isPlaying = false;
  var enabled = localStorage.getItem(KEY_ON) !== "off";
  var muted = localStorage.getItem(KEY_MUTED) === "on";
  var volume = parseFloat(localStorage.getItem(KEY_VOL));
  if (isNaN(volume) || volume < 0 || volume > 1) volume = 0.45;

  function hz(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  function makeReverbBuffer(c, seconds, decay) {
    var len = Math.floor(c.sampleRate * seconds);
    var buf = c.createBuffer(2, len, c.sampleRate);
    for (var ch = 0; ch < 2; ch++) {
      var d = buf.getChannelData(ch);
      for (var i = 0; i < len; i++) {
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay);
      }
    }
    return buf;
  }

  function addFeltPiano(c, dest, midi, start, dur, vol) {
    var f = hz(midi);
    // Warm fundamental + very soft harmonic overtone through low-pass filter
    var lp = c.createBiquadFilter();
    lp.type = "lowpass";
    lp.frequency.setValueAtTime(1150, start);
    lp.frequency.exponentialRampToValueAtTime(380, start + dur);

    var g = c.createGain();
    g.gain.setValueAtTime(0.0001, start);
    g.gain.linearRampToValueAtTime(vol, start + 0.045);
    g.gain.exponentialRampToValueAtTime(vol * 0.42, start + dur * 0.35);
    g.gain.exponentialRampToValueAtTime(0.0001, start + dur);

    var o1 = c.createOscillator();
    o1.type = "triangle"; o1.frequency.setValueAtTime(f, start);
    var o2 = c.createOscillator();
    o2.type = "sine"; o2.frequency.setValueAtTime(f * 2, start);
    var g2 = c.createGain(); g2.gain.value = 0.14;

    o1.connect(lp); o2.connect(g2); g2.connect(lp);
    lp.connect(g); g.connect(dest);
    o1.start(start); o2.start(start);
    o1.stop(start + dur + 0.08); o2.stop(start + dur + 0.08);
  }

  function addWarmStrings(c, dest, midi, start, dur, vol) {
    var lp = c.createBiquadFilter();
    lp.type = "lowpass";
    lp.frequency.value = 620;

    var g = c.createGain();
    g.gain.setValueAtTime(0.0001, start);
    g.gain.linearRampToValueAtTime(vol, start + 1.8);
    g.gain.setValueAtTime(vol, start + dur - 1.9);
    g.gain.linearRampToValueAtTime(0.0001, start + dur);

    [-6, 6].forEach(function (det) {
      var o = c.createOscillator();
      o.type = "sawtooth";
      o.frequency.setValueAtTime(hz(midi), start);
      o.detune.value = det;
      o.connect(lp);
      o.start(start);
      o.stop(start + dur + 0.1);
    });
    lp.connect(g); g.connect(dest);
  }

  function addSoftBass(c, dest, midi, start, dur, vol) {
    var o = c.createOscillator();
    var g = c.createGain();
    o.type = "sine";
    o.frequency.setValueAtTime(hz(midi), start);
    g.gain.setValueAtTime(0.0001, start);
    g.gain.linearRampToValueAtTime(vol, start + 0.25);
    g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
    o.connect(g); g.connect(dest);
    o.start(start); o.stop(start + dur + 0.1);
  }

  function renderAmbientLoop(sr) {
    var c = new OfflineAudioContext(2, Math.ceil(sr * LOOP_SECONDS), sr);
    var conv = c.createConvolver();
    conv.buffer = makeReverbBuffer(c, 3.2, 2.6);
    var wet = c.createGain(); wet.gain.value = 0.42;
    var dry = c.createGain(); dry.gain.value = 0.68;
    var bus = c.createGain(); bus.gain.value = 0.85;
    bus.connect(dry); dry.connect(c.destination);
    bus.connect(conv); conv.connect(wet); wet.connect(c.destination);

    // Subtle warm room atmosphere (heavily filtered pink-ish air)
    var airLen = Math.ceil(sr * LOOP_SECONDS);
    var air = c.createBuffer(1, airLen, sr);
    var ad = air.getChannelData(0);
    var last = 0;
    for (var k = 0; k < airLen; k++) {
      var w = Math.random() * 2 - 1;
      last = (last + 0.02 * w) / 1.02;
      ad[k] = last * 0.4;
    }
    var airSrc = c.createBufferSource(); airSrc.buffer = air;
    var airFilter = c.createBiquadFilter(); airFilter.type = "lowpass"; airFilter.frequency.value = 420;
    var airGain = c.createGain(); airGain.gain.value = 0.028;
    airSrc.connect(airFilter); airFilter.connect(airGain); airGain.connect(c.destination);
    airSrc.start(0);

    var barLen = LOOP_SECONDS / CHORDS.length;
    CHORDS.forEach(function (ch, idx) {
      var barStart = idx * barLen;
      // Soft double bass root
      addSoftBass(c, bus, ch.bass, barStart + 0.05, barLen * 0.92, 0.22);
      // Warm felt-piano rolled chord
      ch.notes.forEach(function (m, ni) {
        addFeltPiano(c, bus, m, barStart + 0.12 + ni * 0.11, barLen * 0.82, 0.048);
      });
      // Atmospheric velvet string pad on root & fifth/minor7
      addWarmStrings(c, bus, ch.notes[0], barStart, barLen + 0.2, 0.015);
      addWarmStrings(c, bus, ch.notes[2], barStart, barLen + 0.2, 0.012);
      // Sparse detective-film melody
      (MELODY[idx] || []).forEach(function (n) {
        addFeltPiano(c, bus, n[1], barStart + n[0], n[2], 0.062);
      });
    });

    return c.startRendering();
  }

  function applyGain() {
    if (!ctx || !master) return;
    var target = (enabled && isPlaying && !muted) ? volume : 0;
    master.gain.setTargetAtTime(target, ctx.currentTime, 0.25);
  }

  function ensureCtx() {
    if (ctx || !(window.AudioContext || window.webkitAudioContext)) return ctx;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain();
    master.gain.value = 0;
    master.connect(ctx.destination);
    return ctx;
  }

  function startAudio() {
    var c = ensureCtx();
    if (!c) return;
    c.resume().then(function () {
      if (started) { isPlaying = true; applyGain(); paintUI(); return; }
      if (rendering) return;
      rendering = true;
      renderAmbientLoop(c.sampleRate).then(function (buf) {
        loopBuf = buf;
        loopSrc = c.createBufferSource();
        loopSrc.buffer = loopBuf;
        loopSrc.loop = true;
        loopSrc.connect(master);
        loopSrc.start(0);
        started = true;
        isPlaying = true;
        rendering = false;
        applyGain();
        paintUI();
      }).catch(function () { rendering = false; });
    });
  }

  function togglePlay() {
    if (!enabled) {
      enabled = true;
      localStorage.setItem(KEY_ON, "on");
      startAudio();
      return;
    }
    if (isPlaying) {
      isPlaying = false;
      enabled = false;
      localStorage.setItem(KEY_ON, "off");
      applyGain();
      paintUI();
    } else {
      startAudio();
    }
  }

  function toggleMute() {
    muted = !muted;
    localStorage.setItem(KEY_MUTED, muted ? "on" : "off");
    applyGain();
    paintUI();
  }

  function setVolume(val) {
    volume = Math.max(0, Math.min(1, parseFloat(val) || 0));
    localStorage.setItem(KEY_VOL, String(volume));
    if (volume > 0 && muted) { muted = false; localStorage.setItem(KEY_MUTED, "off"); }
    applyGain();
    paintUI();
  }

  function paintUI() {
    var active = enabled && isPlaying && !muted;
    document.querySelectorAll("[data-ambience-toggle]").forEach(function (btn) {
      btn.innerHTML = active
        ? '<i class="bi bi-pause-fill text-gold"></i> <span class="d-none d-md-inline">Noir Score</span>'
        : '<i class="bi bi-play-fill text-muted-noir"></i> <span class="d-none d-md-inline">Play Score</span>';
    });
    document.querySelectorAll("[data-score-mute]").forEach(function (btn) {
      btn.innerHTML = muted
        ? '<i class="bi bi-volume-mute-fill text-danger"></i>'
        : '<i class="bi bi-volume-up-fill text-gold"></i>';
    });
    document.querySelectorAll("[data-score-volume]").forEach(function (sl) {
      sl.value = String(Math.round(volume * 100));
    });
  }

  // Gentle, restrained stings (no harsh sawtooth buzzers)
  function sting(kind) {
    if (!enabled || muted || !isPlaying) return;
    var c = ensureCtx();
    if (!c) return;
    var t = c.currentTime;
    if (kind === "clue") {
      addFeltPiano(c, master, 69, t, 2.2, 0.08);
      addFeltPiano(c, master, 72, t + 0.2, 2.4, 0.06);
    } else if (kind === "wrong") {
      addFeltPiano(c, master, 45, t, 1.8, 0.09);
      addFeltPiano(c, master, 44, t + 0.14, 1.8, 0.07);
    } else if (kind === "win") {
      [50, 57, 62, 69].forEach(function (m, i) {
        addFeltPiano(c, master, m, t + i * 0.22, 2.8, 0.08);
      });
    }
  }

  window.Score = {
    start: startAudio,
    toggle: togglePlay,
    toggleMute: toggleMute,
    setVolume: setVolume,
    isOn: function () { return enabled && isPlaying && !muted; },
    sting: sting,
    tense: function () {},
    status: function () { return { started: started, playing: isPlaying, muted: muted, volume: volume }; }
  };

  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-ambience-toggle]")) { togglePlay(); return; }
    if (e.target.closest("[data-score-mute]")) { toggleMute(); return; }
  });
  document.addEventListener("input", function (e) {
    if (e.target.matches("[data-score-volume]")) {
      setVolume(parseFloat(e.target.value) / 100);
    }
  });
  document.addEventListener("DOMContentLoaded", paintUI);
})();
