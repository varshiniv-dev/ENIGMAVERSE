/* Window Controls Overlay: when the app runs in a desktop window, the top bar uses the title area. */
(function () {
  if (!("windowControlsOverlay" in navigator)) return;
  var wco = navigator.windowControlsOverlay;
  function apply() {
    var r = wco.getTitlebarAreaRect();
    document.documentElement.style.setProperty("--wco-width", r.width + "px");
    document.documentElement.style.setProperty("--wco-height", r.height + "px");
  }
  wco.addEventListener("geometrychange", apply);
  apply();
  document.body.classList.add("wco-on");
})();
