(function () {
  function drawRedYarnThreads() {
    let svg = document.getElementById("enigma-yarn-layer");
    if (!svg) {
      svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("id", "enigma-yarn-layer");
      document.body.prepend(svg);
    }

    const cards = Array.from(document.querySelectorAll(".row .dossier-card")).slice(0, 8);
    if (cards.length < 2) {
      svg.innerHTML = "";
      return;
    }

    const paths = [];
    for (let i = 0; i < cards.length - 1; i++) {
      const r1 = cards[i].getBoundingClientRect();
      const r2 = cards[i + 1].getBoundingClientRect();
      if (r1.width === 0 || r2.width === 0) continue;

      const x1 = r1.left + r1.width / 2;
      const y1 = r1.top + 2;
      const x2 = r2.left + r2.width / 2;
      const y2 = r2.top + 2;
      const midX = (x1 + x2) / 2;
      const sagY = Math.max(y1, y2) + 28;

      paths.push(
        `<path d="M ${x1} ${y1} Q ${midX} ${sagY} ${x2} ${y2}" fill="none" stroke="var(--ev-yarn-color)" stroke-width="2" stroke-dasharray="6 3" />`
      );
    }
    svg.innerHTML = paths.join("");
  }

  function animateCharacterDialogue() {
    document.querySelectorAll("[data-typing-text]").forEach((el) => {
      const fullText = el.getAttribute("data-typing-text") || "";
      if (!fullText || el.dataset.typedDone) return;
      el.dataset.typedDone = "1";
      el.textContent = "";
      let idx = 0;
      const timer = setInterval(() => {
        el.textContent += fullText[idx] || "";
        idx++;
        if (idx >= fullText.length) clearInterval(timer);
      }, 16);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    drawRedYarnThreads();
    animateCharacterDialogue();
    window.addEventListener("resize", drawRedYarnThreads);
    window.addEventListener("scroll", drawRedYarnThreads, { passive: true });
  });
})();