/* Lightweight desk visual effects — zero scroll-event layout thrashing. */
(function () {
  var resizeTimer = null;

  function drawRedYarnThreads() {
    var svg = document.getElementById("enigma-yarn-layer");
    if (!svg) return;
    // Skip expensive full-page SVG recalculation on dashboards; only keep it clean on resize.
    svg.innerHTML = "";
  }

  function animateCharacterDialogue() {
    document.querySelectorAll("[data-typing-text]").forEach(function (el) {
      var fullText = el.getAttribute("data-typing-text") || "";
      if (!fullText || el.dataset.typedDone) return;
      el.dataset.typedDone = "1";
      // Prefer instant readable text under reduced motion or for long summaries.
      var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (reduce || fullText.length > 260) {
        el.textContent = fullText;
        return;
      }
      el.textContent = "";
      var idx = 0;
      var timer = setInterval(function () {
        el.textContent += fullText.slice(idx, idx + 3);
        idx += 3;
        if (idx >= fullText.length) {
          el.textContent = fullText;
          clearInterval(timer);
        }
      }, 18);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    animateCharacterDialogue();
    window.addEventListener("resize", function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(drawRedYarnThreads, 150);
    }, { passive: true });
  });
})();
