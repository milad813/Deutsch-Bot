/* Web Push opt-in from the settings page. Server stores the subscription. */
(function () {
  function decodeBase64(value) {
    var padded = (value + "=".repeat((4 - (value.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/");
    var raw = atob(padded);
    var bytes = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i += 1) bytes[i] = raw.charCodeAt(i);
    return bytes;
  }

  function post(url, body) {
    var headers = { "Content-Type": "application/json", "X-Requested-With": "XMLHttpRequest" };
    if (window.deutschApp && window.deutschApp.csrfToken) headers["X-CSRFToken"] = window.deutschApp.csrfToken();
    return fetch(url, { method: "POST", credentials: "same-origin", headers: headers, body: JSON.stringify(body) });
  }

  function setStatus(text) {
    var node = document.querySelector("[data-push-status]");
    if (node) node.textContent = text;
  }

  async function enable(box) {
    if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
      setStatus("مرورگر از اعلان PWA پشتیبانی نمی‌کند.");
      return;
    }
    var permission = await Notification.requestPermission();
    if (permission !== "granted") {
      setStatus("اجازهٔ اعلان داده نشد.");
      return;
    }
    var registration = await navigator.serviceWorker.ready;
    var existing = await registration.pushManager.getSubscription();
    var subscription = existing || await registration.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: decodeBase64(box.getAttribute("data-vapid-public-key")),
    });
    var response = await post("/api/v1/reminders/subscribe/", subscription.toJSON());
    setStatus(response.ok ? "اعلان مرورگر فعال شد." : "ثبت اشتراک انجام نشد.");
  }

  async function disable() {
    var registration = await navigator.serviceWorker.getRegistration();
    var subscription = registration && await registration.pushManager.getSubscription();
    if (!subscription) {
      setStatus("اعلان فعالی وجود ندارد.");
      return;
    }
    await post("/api/v1/reminders/unsubscribe/", { endpoint: subscription.endpoint });
    await subscription.unsubscribe();
    setStatus("اعلان مرورگر حذف شد.");
  }

  document.addEventListener("click", function (event) {
    var target = event.target.closest("[data-push-enable], [data-push-disable]");
    if (!target) return;
    var box = target.closest("[data-push-box]");
    if (!box) return;
    event.preventDefault();
    if (target.hasAttribute("data-push-enable")) enable(box);
    else disable();
  });
})();
