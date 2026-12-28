/* Inspector Lumen: a small detective who walks along the bottom of the screen,
   pauses to look around, and offers tips in a speech bubble. Click him for a tip. */
(function () {
  var root = document.getElementById("inspectorWalker");
  if (!root) return;
  var fig = document.getElementById("inspectorFigure");
  var bubble = document.getElementById("inspectorBubble");
  var OFF_KEY = "enigma_inspector_off";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var TIPS = {
    default: [
      "Every clue has a secret. Every secret has a story.",
      "Click a document and highlight the words that matter.",
      "Pin two pieces of evidence, then connect them with a string.",
      "A good detective writes things down. Try the Field Journal.",
      "Solve a puzzle, then the Next puzzle key takes you on."
    ],
    case: [
      "Read the alibis first, then check each one against a record.",
      "Look for the photograph. Photos don't lie about time.",
      "Two records that disagree are a clue, not a mistake.",
      "Highlight a name every time it appears. Repetition matters."
    ],
    scene: [
      "Open every object before you ask any questions.",
      "Stuck? The Detective's hint button unlocks a nudge.",
      "A clue that appears twice is worth a second look."
    ]
  };

  var x = Math.random() * (window.innerWidth - 80);
  var dir = Math.random() < 0.5 ? 1 : -1;
  var speed = 46;
  var walking = false, pauseUntil = 0, bubbleUntil = 0, lastT = performance.now();
  var section = document.body.getAttribute("data-section") || "";
  var pool = /investigation|challenge|case/.test(section) ? TIPS.case
           : /scene/.test(section) ? TIPS.scene : TIPS.default;

  function say(text, ms) {
    bubble.textContent = text;
    bubble.classList.add("show");
    bubbleUntil = performance.now() + (ms || 5200);
  }

  function randomTip() { return pool[Math.floor(Math.random() * pool.length)]; }

  function setWalking(on) {
    walking = on;
    root.classList.toggle("is-walking", on && !reduce);
  }

  function pickNext(now) {
    var maxX = window.innerWidth - 74;
    if (Math.random() < 0.35) dir = -dir;
    if (x <= 0) dir = 1;
    if (x >= maxX) dir = -1;
    setWalking(true);
    pauseUntil = now + 1800 + Math.random() * 1200;
  }

  function frame(now) {
    var dt = Math.min(0.05, (now - lastT) / 1000);
    lastT = now;
    if (root.classList.contains("off")) { requestAnimationFrame(frame); return; }

    if (!reduce) {
      if (walking) {
        x += dir * speed * dt;
        if (x <= 0 || x >= window.innerWidth - 74) { x = Math.max(0, Math.min(window.innerWidth - 74, x)); setWalking(false); pauseUntil = now + 2500 + Math.random() * 2500; }
        if (now > pauseUntil + 9000) setWalking(false);
      } else if (now > pauseUntil) {
        pickNext(now);
      }
    }
    fig.style.transform = "translateX(" + x + "px) scaleX(" + (dir === 1 ? 1 : -1) + ")";
    bubble.style.transform = "translateX(" + (x - 20) + "px) scaleX(" + (dir === 1 ? 1 : -1) + ")";

    if (bubble.classList.contains("show") && now > bubbleUntil) bubble.classList.remove("show");
    if (!bubble.classList.contains("show") && !walking && now > pauseUntil + 800 && Math.random() < 0.0025) {
      say(randomTip());
    }
    requestAnimationFrame(frame);
  }

  fig.addEventListener("click", function () { say(randomTip(), 6000); });

  if (localStorage.getItem(OFF_KEY) === "1") root.classList.add("off");
  window.addEventListener("resize", function () { x = Math.min(x, window.innerWidth - 74); });
  setTimeout(function () { say("Welcome back, Agent. Click me for a tip.", 5500); }, 1200);
  requestAnimationFrame(frame);

  window.Inspector = {
    hide: function () { root.classList.add("off"); localStorage.setItem(OFF_KEY, "1"); },
    show: function () { root.classList.remove("off"); localStorage.removeItem(OFF_KEY); }
  };
})();
