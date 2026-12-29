/* Notification switch on the Settings page. Only works when the server has a VAPID public key. */
(function () {
  var btn = document.getElementById("pushToggle");
  var note = document.getElementById("pushNote");
  if (!btn || !note) return;
  function say(t) { note.textContent = t; }
  if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window)) {
    say("Notifications are not supported on this browser.");
    return;
  }
  function keyBytes(s) {
    var pad = "=".repeat((4 - (s.length % 4)) % 4);
    var raw = atob((s + pad).replace(/-/g, "+").replace(/_/g, "/"));
    var out = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
    return out;
  }
  async function refresh() {
    var reg = await navigator.serviceWorker.ready;
    var sub = await reg.pushManager.getSubscription();
    btn.textContent = sub ? "Turn notifications off" : "Turn notifications on";
    say(sub ? "Notifications are on for this device." : "Get a message when a new lead is ready.");
    return sub;
  }
  fetch("/api/push/key").then(function (r) { return r.json(); }).then(function (d) {
    if (!d.key) { say("Notifications are not set up on this server yet."); return; }
    btn.disabled = false;
    refresh();
    btn.addEventListener("click", async function () {
      var reg = await navigator.serviceWorker.ready;
      var sub = await reg.pushManager.getSubscription();
      var headers = { "Content-Type": "application/json", "X-CSRFToken": getCsrfToken() };
      if (sub) {
        await fetch("/api/push/unsubscribe", { method: "POST", headers: headers, body: JSON.stringify({ endpoint: sub.endpoint }) });
        await sub.unsubscribe();
      } else {
        var perm = await Notification.requestPermission();
        if (perm !== "granted") { say("Permission was not given."); return; }
        sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(d.key) });
        var j = sub.toJSON();
        var res = await fetch("/api/push/subscribe", { method: "POST", headers: headers, body: JSON.stringify({ endpoint: j.endpoint, keys: j.keys }) });
        var out = await res.json();
        say(out.message || out.error);
      }
      refresh();
    });
  }).catch(function () { say("Could not check notification support."); });
})();
