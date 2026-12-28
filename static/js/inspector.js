/* Inspector Lumen: calm, stationary corner detective guide.
   Zero animation loops (zero lag). Click him anytime for a context-aware clue! */
(function () {
  var root = document.getElementById("inspectorWalker");
  if (!root) return;
  var fig = document.getElementById("inspectorFigure");
  var bubble = document.getElementById("inspectorBubble");
  var OFF_KEY = "enigma_inspector_off";

  var TIPS = {
    default: [
      "Every clue has a secret. Click me anytime for a nudge.",
      "Try Case #000 Showcase for printable dossiers and a locked-room murder.",
      "Press Ctrl+Shift+K from anywhere to open the hidden Relay Terminal.",
      "Visit The Omega Project to see how every division connects.",
      "A good detective writes things down — use the Field Journal."
    ],
    case: [
      "Read every alibi first, then check it against the timestamped logs.",
      "Check the Timeline tab on the Evidence Board to spot collisions.",
      "Two records that disagree are a clue, not a mistake.",
      "Highlight key phrases inside documents and click a suspect badge to flag contradictions."
    ],
    scene: [
      "Inspect every object in the scene before questioning suspects.",
      "Some interview questions unlock only after you collect matching evidence.",
      "Stuck? Click the Detective's hint button for a gentle nudge."
    ],
    showcase: [
      "Compare Marcus Hale's 21:55 dry-exit claim with the weather gauge (EV-03).",
      "Check when the South Gate exit barrier actually lifted (EV-04).",
      "Every dossier page has a Download / Print PDF button at the top."
    ],
    omega: [
      "Clear each division mission to reveal the hidden keyword for that chapter.",
      "Locked chapters stay sealed until the previous chapter is completed."
    ],
    redacted: [
      "Use the surrounding sentence structure — each blank is a single clear word.",
      "Need help? Toggle Show Hints inside any memo card."
    ],
    terminal: [
      "Start with `ls` and `cat README.txt` to inspect the hidden archive.",
      "Read both `dead_drop.log` and `cipher_note.txt` to crack the Caesar shift."
    ]
  };

  var section = (document.body.getAttribute("data-section") || "").toLowerCase();
  var pool = section.indexOf("showcase") !== -1 ? TIPS.showcase
           : section.indexOf("omega") !== -1 ? TIPS.omega
           : section.indexOf("redacted") !== -1 ? TIPS.redacted
           : section.indexOf("terminal") !== -1 ? TIPS.terminal
           : /scene|crime/.test(section) ? TIPS.scene
           : /investigation|challenge|case/.test(section) ? TIPS.case
           : TIPS.default;

  var tipIdx = 0;
  var hideTimer = null;

  function say(text, ms) {
    bubble.textContent = text;
    bubble.classList.add("show");
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () { bubble.classList.remove("show"); }, ms || 5200);
  }

  function nextTip() {
    var tip = pool[tipIdx % pool.length];
    tipIdx += 1;
    return tip;
  }

  fig.addEventListener("click", function () {
    say(nextTip(), 6200);
  });

  if (localStorage.getItem(OFF_KEY) === "1") root.classList.add("off");

  window.Inspector = {
    hide: function () { root.classList.add("off"); localStorage.setItem(OFF_KEY, "1"); },
    show: function () { root.classList.remove("off"); localStorage.removeItem(OFF_KEY); },
    tip: function () { say(nextTip(), 6200); }
  };
})();
