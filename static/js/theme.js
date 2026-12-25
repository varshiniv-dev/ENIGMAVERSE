(function () {
  const STORAGE_KEY = "enigmaverse_theme";

  function getPreferredTheme() {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === "light" || saved === "dark") {
      return saved;
    }
    return "dark";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(STORAGE_KEY, theme);

    document.querySelectorAll("[data-theme-label]").forEach((el) => {
      el.textContent = theme === "light" ? "Light Archive" : "Midnight Noir";
    });

    document.querySelectorAll("[data-theme-icon]").forEach((el) => {
      el.className = theme === "light" ? "bi bi-sun-fill text-gold" : "bi bi-moon-stars-fill text-gold";
    });

    // Sync any active CodeMirror editors on the page
    document.querySelectorAll(".CodeMirror").forEach((cmEl) => {
      if (cmEl.CodeMirror) {
        cmEl.CodeMirror.setOption("theme", theme === "light" ? "default" : "material-darker");
      }
    });

    window.dispatchEvent(new CustomEvent("enigmaverse:themechange", { detail: { theme } }));
  }

  // Apply immediately before first paint to prevent theme flash
  applyTheme(getPreferredTheme());

  document.addEventListener("DOMContentLoaded", () => {
    applyTheme(getPreferredTheme());

    document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-theme") || "dark";
        const next = current === "dark" ? "light" : "dark";
        applyTheme(next);
      });
    });
  });
})();