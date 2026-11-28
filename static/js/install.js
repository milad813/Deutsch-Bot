(function () {
  "use strict";

  if (window.isSecureContext && "serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register(document.body.dataset.serviceWorker).catch(function (error) {
        console.warn("Deutsch-Bot service worker could not start:", error);
      });
    }, { once: true });
  }

  var dialog = document.getElementById("install-dialog");
  if (!dialog || typeof dialog.showModal !== "function") return;

  var displayMode = window.matchMedia("(display-mode: standalone)");
  var ios = /iPhone|iPad|iPod/.test(navigator.userAgent)
    || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var prompt = null;
  var installed = false;
  var returnFocus = null;
  var nativeButton = dialog.querySelector("[data-native-install]");

  function update() {
    var runningAsApp = installed || displayMode.matches || navigator.standalone === true;
    document.querySelectorAll("[data-open-install]").forEach(function (button) {
      button.hidden = runningAsApp;
    });
    nativeButton.hidden = !prompt;
    dialog.querySelector("[data-install-insecure]").hidden = window.isSecureContext;
    if (runningAsApp && dialog.open) dialog.close();
  }

  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    prompt = event;
    update();
  });
  window.addEventListener("appinstalled", function () {
    installed = true;
    prompt = null;
    update();
  });
  if (displayMode.addEventListener) displayMode.addEventListener("change", update);
  document.addEventListener("deutsch:pagechange", update);

  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-open-install]");
    if (!button || dialog.open) return;
    var accountMenu = button.closest("details.user-menu");
    returnFocus = accountMenu ? accountMenu.querySelector("summary") : button;
    if (accountMenu) accountMenu.open = false;
    dialog.querySelector("[data-install-ios]").open = ios && !prompt;
    dialog.querySelector("[data-install-other]").open = !ios && !prompt;
    dialog.showModal();
  });

  nativeButton.addEventListener("click", async function () {
    if (!prompt) return;
    var installEvent = prompt;
    prompt = null;
    nativeButton.disabled = true;
    try {
      await installEvent.prompt();
      var choice = await installEvent.userChoice;
      if (choice.outcome === "accepted") installed = true;
    } catch (error) {
      // The manual installation guide is still available.
    } finally {
      nativeButton.disabled = false;
      if (!installed) {
        var guide = dialog.querySelector(ios ? "[data-install-ios]" : "[data-install-other]");
        guide.open = true;
        if (dialog.open) guide.querySelector("summary").focus();
      }
      update();
    }
  });

  dialog.addEventListener("close", function () {
    if (returnFocus && !returnFocus.hidden) returnFocus.focus();
    returnFocus = null;
  });
  update();
})();
