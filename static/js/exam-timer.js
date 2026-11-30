/* Timed exam countdown: server-clock based; at zero asks the server to close the section. */
(function () {
  var sentFor = "";

  function format(seconds) {
    var minutes = Math.floor(seconds / 60);
    var rest = seconds % 60;
    return (minutes < 10 ? "0" : "") + minutes + ":" + (rest < 10 ? "0" : "") + rest;
  }

  function expire(url) {
    var headers = { "Accept": "application/json", "X-Requested-With": "XMLHttpRequest" };
    if (window.deutschApp && window.deutschApp.csrfToken) headers["X-CSRFToken"] = window.deutschApp.csrfToken();
    fetch(url, { method: "POST", credentials: "same-origin", headers: headers })
      .catch(function () {})
      .finally(function () { window.location.reload(); });
  }

  function init() {
    var root = document.querySelector("[data-exam-timer]");
    if (!root || root.dataset.examReady === "1") return;
    root.dataset.examReady = "1";
    var deadline = Number(root.getAttribute("data-exam-deadline")) || 0;
    var serverNow = Number(root.getAttribute("data-exam-server-now")) || Date.now();
    var skew = serverNow - Date.now();
    var url = root.getAttribute("data-exam-expire-url");
    var out = root.querySelector("[data-exam-countdown]");

    function tick() {
      var remaining = Math.max(0, Math.floor((deadline - (Date.now() + skew)) / 1000));
      if (out) {
        out.textContent = format(remaining);
        if (remaining <= 60) out.setAttribute("aria-live", "polite");
      }
      root.classList.toggle("is-low", remaining <= 60);
      var marker = String(deadline);
      if (remaining <= 0 && url && sentFor !== marker) {
        sentFor = marker;
        expire(url);
      }
    }
    tick();
    setInterval(tick, 500);
  }

  document.addEventListener("DOMContentLoaded", init);
  document.addEventListener("deutsch:pagechange", init);
  setInterval(init, 1000);
})();
