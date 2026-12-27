/* ENIGMAVERSE theme engine: runs in <head> so the right theme paints first. */
(function () {
  var KEY = "enigmaverse_theme";

  function saved() {
    try {
      var v = localStorage.getItem(KEY);
      return v === "light" || v === "dark" ? v : null;
    } catch (e) { return null; }
  }

  function current() {
    return document.documentElement.getAttribute("data-theme") || saved() || "dark";
  }

  function apply(theme) {
    var root = document.documentElement;
    root.setAttribute("data-theme", theme);
    // Bootstrap components follow this attribute, so both must change together.
    root.setAttribute("data-bs-theme", theme === "light" ? "light" : "dark");
    try { localStorage.setItem(KEY, theme); } catch (e) {}

    document.querySelectorAll("[data-theme-label]").forEach(function (el) {
      el.textContent = theme === "light" ? "Light Archive" : "Midnight Noir";
    });
    document.querySelectorAll("[data-theme-icon]").forEach(function (el) {
      el.className = theme === "light" ? "bi bi-sun-fill text-gold" : "bi bi-moon-stars-fill text-gold";
    });
    document.querySelectorAll(".CodeMirror").forEach(function (cm) {
      if (cm.CodeMirror) {
        cm.CodeMirror.setOption("theme", theme === "light" ? "default" : "material-darker");
      }
    });
    window.dispatchEvent(new CustomEvent("enigmaverse:themechange", { detail: { theme: theme } }));
  }

  // First paint: use the saved choice (default dark).
  apply(saved() || "dark");

  // Delegated click handler: works for every toggle button on every page, bound once.
  document.addEventListener("click", function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-theme-toggle]") : null;
    if (!btn) return;
    apply(current() === "light" ? "dark" : "light");
  });

  // Refresh labels and icons once the buttons exist in the DOM.
  document.addEventListener("DOMContentLoaded", function () { apply(current()); });
})();
