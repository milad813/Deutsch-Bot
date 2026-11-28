/* Microphone and preview lifetime for the speaking page. */
(function () {
  "use strict";

  let mountedRecorder = null;

  window.initSpeakingRecorder = function (root) {
    const shell = root.querySelector("[data-speaking-recorder]");
    if (!shell || mountedRecorder?.shell === shell) return;
    const startButton = shell.querySelector("[data-record-start]");
    const stopButton = shell.querySelector("[data-record-stop]");
    const clearButton = shell.querySelector("[data-record-clear]");
    const timer = shell.querySelector("[data-record-timer]");
    const status = shell.querySelector("[data-mic-status]");
    const preview = shell.querySelector("[data-record-preview]");
    const fileInput = shell.querySelector("[data-record-file]");
    const durationInput = shell.querySelector("[data-record-duration]");
    if (!startButton || !fileInput) return;

    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      startButton.hidden = true;
      status.textContent = "مرورگرت ضبط صدا را پشتیبانی نمی‌کند؛ پاسخ را در کادر متن بنویس.";
      return;
    }

    let stream = null;
    let recorder = null;
    let interval = null;
    let seconds = 0;
    let previewUrl = null;
    let requestVersion = 0;

    function updateTimer() {
      timer.textContent = Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
    }

    function clearTimer() {
      window.clearInterval(interval);
      interval = null;
    }

    function releaseMicrophone() {
      clearTimer();
      stream?.getTracks().forEach((track) => track.stop());
      stream = null;
    }

    function stop() {
      clearTimer();
      if (recorder && recorder.state !== "inactive") recorder.stop();
    }

    function reset() {
      requestVersion += 1;
      if (recorder) {
        recorder.onstop = null;
        recorder.ondataavailable = null;
        recorder.onerror = null;
        stop();
        recorder = null;
      }
      releaseMicrophone();
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      previewUrl = null;
      preview.hidden = true;
      preview.removeAttribute("src");
      preview.load();
      fileInput.value = "";
      durationInput.value = "0";
      seconds = 0;
      updateTimer();
      startButton.hidden = false;
      startButton.disabled = false;
      stopButton.hidden = true;
      clearButton.hidden = true;
      status.textContent = "";
    }

    function setPreview(chunks, mimeType) {
      releaseMicrophone();
      const blob = new Blob(chunks, { type: mimeType });
      const extension = mimeType.includes("mp4") ? "m4a" : mimeType.includes("ogg") ? "ogg" : "webm";
      previewUrl = URL.createObjectURL(blob);
      preview.src = previewUrl;
      preview.hidden = false;
      stopButton.hidden = true;
      clearButton.hidden = false;

      try {
        if (!blob.size || blob.size > 10 * 1024 * 1024) throw new Error("invalid recording size");
        const transfer = new DataTransfer();
        transfer.items.add(new File([blob], "speaking." + extension, { type: mimeType }));
        fileInput.files = transfer.files;
        durationInput.value = String(Math.max(1000, seconds * 1000));
        status.textContent = "ضبط آماده است؛ اول گوش بده، بعد ارسال کن.";
      } catch (error) {
        status.textContent = "آماده‌سازی ضبط برای ارسال ناموفق بود. ضبط را حذف کن و دوباره تلاش کن یا پاسخ را بنویس.";
      }
    }

    async function start() {
      const version = ++requestVersion;
      startButton.disabled = true;
      let media;
      try {
        media = await navigator.mediaDevices.getUserMedia({ audio: true });
      } catch (error) {
        if (requestVersion !== version) return;
        startButton.disabled = false;
        status.textContent = "دسترسی به میکروفن داده نشد؛ پاسخ را در کادر متن بنویس.";
        return;
      }
      if (requestVersion !== version || !shell.isConnected) {
        media.getTracks().forEach((track) => track.stop());
        return;
      }

      stream = media;
      try {
        const mimeType = ["audio/webm", "audio/mp4", "audio/ogg"].find(
          (type) => MediaRecorder.isTypeSupported?.(type)
        );
        const activeRecorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
        const chunks = [];
        recorder = activeRecorder;
        activeRecorder.ondataavailable = (event) => {
          if (event.data?.size) chunks.push(event.data);
        };
        activeRecorder.onstop = () => {
          recorder = null;
          setPreview(chunks, activeRecorder.mimeType || chunks[0]?.type || "audio/webm");
        };
        activeRecorder.onerror = failRecording;
        activeRecorder.start();
      } catch (error) {
        failRecording();
        return;
      }
      startButton.hidden = true;
      stopButton.hidden = false;
      status.textContent = "در حال ضبط…";
      interval = window.setInterval(() => {
        seconds += 1;
        updateTimer();
        if (seconds >= 90) stop();
      }, 1000);
    }

    function failRecording() {
      reset();
      status.textContent = "ضبط صدا شروع نشد یا قطع شد؛ دوباره تلاش کن یا پاسخ را بنویس.";
    }

    startButton.addEventListener("click", start);
    stopButton.addEventListener("click", stop);
    clearButton.addEventListener("click", reset);
    mountedRecorder = { shell, reset };
    updateTimer();
  };

  document.addEventListener("deutsch:beforepagechange", () => {
    mountedRecorder?.reset();
    mountedRecorder = null;
  });
  window.addEventListener("pagehide", () => mountedRecorder?.reset());
})();
