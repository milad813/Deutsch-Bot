/* Minimal, dependency-free interaction helpers (spec 4.1: limited modular JS).
   - reorder widget: clickable tokens, keyboard accessible (no drag required);
     submit stays disabled until an order is chosen (matches the server rule)
   - ä/ö/ü/ß keys inserting at the input cursor
   - theme toggle exposing its state via aria-pressed
   - busy state: submit buttons disable while the form is being sent
   All behaviour is progressive enhancement; forms submit without JS too. */
(function () {
  "use strict";

  function initReorderWidgets(root) {
    root.querySelectorAll("[data-token-widget]").forEach(function (widget) {
      if (widget.getAttribute("data-reorder-bound") === "1") return;
      widget.setAttribute("data-reorder-bound", "1");
      var pool = widget.querySelector("[data-token-pool]");
      var answer = widget.querySelector("[data-token-answer]");
      var hidden = widget.querySelector("input[name='token_order']");
      if (!pool || !answer || !hidden) return;
      widget.hidden = false;
      var form = widget.closest("form");
      var submitBtn = form ? form.querySelector("[data-token-submit]") : null;
      var initialOrder = Array.from(pool.querySelectorAll("[data-token-id]"));

      function refresh() {
        var chosen = Array.from(answer.querySelectorAll("[data-token-id]")).map(function (btn) {
          return btn.getAttribute("data-token-id");
        });
        hidden.value = chosen.join(",");
        pool.querySelectorAll("[data-token-id]").forEach(function (btn) {
          btn.setAttribute("aria-pressed", "false");
        });
        answer.querySelectorAll("[data-token-id]").forEach(function (btn) {
          btn.setAttribute("aria-pressed", "true");
        });
        if (submitBtn) submitBtn.disabled = chosen.length !== initialOrder.length;
      }

      function move(btn, from, to) {
        to.appendChild(btn);
        refresh();
      }

      pool.addEventListener("click", function (event) {
        var btn = event.target.closest("[data-token-id]");
        if (btn) move(btn, pool, answer);
      });
      answer.addEventListener("click", function (event) {
        var btn = event.target.closest("[data-token-id]");
        if (btn) move(btn, answer, pool);
      });
      var reset = widget.querySelector("[data-token-reset]");
      if (reset) {
        reset.addEventListener("click", function () {
          initialOrder.forEach(function (btn) { pool.appendChild(btn); });
          refresh();
        });
      }
      refresh();
    });
  }

  function initUmlautKeys(root) {
    root.querySelectorAll("[data-insert-char]").forEach(function (key) {
      if (key.getAttribute("data-char-bound") === "1") return;
      key.setAttribute("data-char-bound", "1");
      key.addEventListener("click", function () {
        var selector = key.getAttribute("data-target");
        var input = document.querySelector(selector);
        if (!input) return;
        var ch = key.getAttribute("data-insert-char");
        var start = input.selectionStart ?? input.value.length;
        var end = input.selectionEnd ?? start;
        input.value = input.value.slice(0, start) + ch + input.value.slice(end);
        input.focus();
        input.selectionStart = input.selectionEnd = start + ch.length;
      });
    });
  }

  function applyThemePressed(btn) {
    var root = document.documentElement;
    var dark = root.classList.contains("dark") ||
      (!root.classList.contains("light") && window.matchMedia("(prefers-color-scheme: dark)").matches);
    btn.setAttribute("aria-pressed", dark ? "true" : "false");
    btn.setAttribute("aria-label", dark ? "تغییر به حالت روشن" : "تغییر به حالت تاریک");
    var use = btn.querySelector("[data-theme-icon] use");
    if (use) {
      var href = use.getAttribute("href") || use.getAttribute("xlink:href") || "";
      use.setAttribute("href", href.replace(/#[^#]*$/, dark ? "#sun" : "#moon"));
    }
  }

  function initThemeToggle(root) {
    root.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      if (btn.getAttribute("data-theme-bound") === "1") return;
      btn.setAttribute("data-theme-bound", "1");
      applyThemePressed(btn);
      btn.addEventListener("click", function () {
        var root = document.documentElement;
        var dark = root.classList.contains("dark") ||
          (!root.classList.contains("light") && window.matchMedia("(prefers-color-scheme: dark)").matches);
        root.classList.toggle("dark", !dark);
        root.classList.toggle("light", dark);
        localStorage.setItem("theme", dark ? "light" : "dark");
        applyThemePressed(btn);
      });
    });
  }

  function initPasswordToggle(root) {
    root.querySelectorAll("[data-password-toggle]").forEach(function (btn) {
      if (btn.getAttribute("data-password-bound") === "1") return;
      var input = document.getElementById(btn.getAttribute("data-password-toggle"));
      if (!input) return;
      btn.setAttribute("data-password-bound", "1");
      btn.addEventListener("click", function () {
        var show = input.type === "password";
        if (show) input.type = "text";
        else input.type = "password";
        btn.setAttribute("aria-pressed", show ? "true" : "false");
        btn.setAttribute("aria-label", show ? "پنهان کردن گذرواژه" : "نمایش گذرواژه");
        btn.textContent = show ? "پنهان" : "نمایش";
      });
    });
  }

  function initBusyState() {
    if (document.documentElement.getAttribute("data-busy-bound") === "1") return;
    document.documentElement.setAttribute("data-busy-bound", "1");
    document.addEventListener("submit", function (event) {
      var form = event.target;
      if (!form || form.getAttribute("data-no-busy") === "1") return;
      if (form.hasAttribute("data-runner-form") || form.hasAttribute("data-ajax-form")
          || form.hasAttribute("data-ajax-search")) return;
      if (form.getAttribute("data-busy") === "1") return; // already sending
      form.setAttribute("data-busy", "1");
      form.setAttribute("aria-busy", "true");
      form.querySelectorAll("button[type='submit']").forEach(function (btn) {
        if (btn !== event.submitter) btn.disabled = true;
      });
      // a form that never leaves (e.g. two-step confirm) resets itself
      window.setTimeout(function () {
        if (document.contains(form) && !form.getAttribute("data-submitted")) {
          form.removeAttribute("data-busy");
          form.removeAttribute("aria-busy");
          form.querySelectorAll("button[type='submit']").forEach(function (btn) {
            btn.disabled = false;
          });
        }
      }, 4000);
      window.addEventListener("pagehide", function () {
        form.setAttribute("data-submitted", "1");
      });
    }, true); // capture: fires before per-form handlers
  }

  function initTwoStepConfirm(root) {
    root.querySelectorAll("[data-confirm-two-step]").forEach(function (btn) {
      if (btn.getAttribute("data-confirm-bound") === "1") return;
      btn.setAttribute("data-confirm-bound", "1");
      var labelNode = btn.querySelector(".control-label");
      var originalLabel = labelNode ? labelNode.textContent : btn.textContent;
      function setLabel(text) {
        if (labelNode) labelNode.textContent = text;
        else btn.textContent = text;
      }
      btn.setAttribute("data-original-label", originalLabel);
      btn.addEventListener("click", function (event) {
        if (btn.getAttribute("data-armed") === "1") return; // second click submits
        event.preventDefault();
        btn.setAttribute("data-armed", "1");
        setLabel(btn.getAttribute("data-confirm-label") || "تأیید");
        btn.classList.add("btn-danger");
        window.setTimeout(function () {
          btn.removeAttribute("data-armed");
          setLabel(btn.getAttribute("data-original-label") || originalLabel);
          btn.classList.remove("btn-danger");
        }, 5000);
      });
    });
  }

  function initFeedbackFocus(root) {
    var feedback = root.getElementById ? root.getElementById("session-feedback") : document.getElementById("session-feedback");
    if (feedback) {
      feedback.focus({ preventScroll: false });
    }
  }

  function runnerField(form, selector) {
    var field = form.querySelector(selector);
    return field ? field.value : "";
  }

  function buildAnswer(form, submitter) {
    var type = form.getAttribute("data-answer-type");
    if (type === "option") {
      return { type: "option", option_id: submitter && submitter.name === "option_id"
        ? submitter.value : runnerField(form, "input[name='option_id']:checked") };
    }
    if (type === "tokens") {
      var raw = runnerField(form, "input[name='token_order']");
      var order = raw.split(",").filter(Boolean);
      return { type: "tokens", order: order };
    }
    return { type: "text", value: runnerField(form, "input[name='answer']") };
  }

  function runnerPayload(form, submitter) {
    if (form.hasAttribute("data-answer-type")) {
      return {
        presentation_id: runnerField(form, "input[name='presentation_id']"),
        idempotency_key: runnerField(form, "input[name='idempotency_key']"),
        answer: buildAnswer(form, submitter),
        used_hint: runnerField(form, "input[name='used_hint']") === "1",
        revealed: runnerField(form, "input[name='reveal']") === "1",
        used_transcript: runnerField(form, "input[name='used_transcript']") === "1",
        smooth: true,
      };
    }
    var rawPayload = runnerField(form, "input[name='payload']");
    if (rawPayload) {
      try {
        return { payload: JSON.parse(rawPayload), smooth: true };
      } catch (error) {
        return { payload: {} };
      }
    }
    return {};
  }

  function replaceRunnerRoot(html) {
    var root = document.getElementById("runner-root");
    if (!root) throw new Error("runner root missing");
    stopSessionAudio();
    root.outerHTML = html;
    var nextRoot = document.getElementById("runner-root");
    if (!nextRoot) throw new Error("runner root missing");
    window.deutschApp.initAll(nextRoot);
    var feedback = document.getElementById("session-feedback");
    var answer = nextRoot.querySelector("[data-a1-question], [autofocus]");
    (feedback || answer || nextRoot).focus({ preventScroll: false });
  }

  function submitRunnerForm(event) {
    var form = event.target;
    if (!form || !form.hasAttribute("data-runner-form")) return;
    var api = form.getAttribute("data-api");
    if (!api) return;
    event.preventDefault();
    if (form.getAttribute("data-runner-sending") === "1") return;
    stopSessionAudio();

    var buttons = Array.from(form.querySelectorAll("button[type='submit'], button:not([type])"));
    var disabledStates = buttons.map(function (button) { return button.disabled; });
    var options = Array.from(form.querySelectorAll("input[type='radio']"));
    var payload = runnerPayload(form, event.submitter);
    if (form.hasAttribute("data-advance-order")) {
      payload.expected_order = Number(form.getAttribute("data-advance-order"));
      payload.smooth = true;
    }
    var activeRoot = form.closest("#runner-root");

    if (form.runnerErrorToast) form.runnerErrorToast.remove();
    form.setAttribute("data-runner-sending", "1");
    form.setAttribute("aria-busy", "true");
    buttons.forEach(function (button) { button.disabled = true; });
    options.forEach(function (option) { option.disabled = true; });
    return fetch(api, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-CSRFToken": window.deutschApp.csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(payload),
    })
      .then(function (response) {
        return response.json().catch(function () {
          throw new Error("invalid response");
        }).then(function (body) {
          if (!response.ok || !body || !body.ok) {
            var message = body && body.error ? body.error.message_fa : "";
            var failure = new Error(message || "درخواست انجام نشد؛ دوباره تلاش کن.");
            failure.userMessage = message || "درخواست انجام نشد؛ دوباره تلاش کن.";
            throw failure;
          }
          if (activeRoot && activeRoot !== document.getElementById("runner-root")) return;
          if (body.message_fa) window.deutschApp.toast(body.message_fa, "success");
          if (body.redirect) return window.deutschApp.navigateTo(body.redirect);
          if (body.ui && body.ui.html) {
            replaceRunnerRoot(body.ui.html);
            if (body.ui.title) document.title = body.ui.title;
            setNav(body.ui.nav_key || "runner");
          }
        });
      })
      .catch(function (error) {
        form.runnerErrorToast = window.deutschApp.toast(
          error && error.userMessage ? error.userMessage : "ارتباط برقرار نشد؛ دوباره تلاش کن.",
          "error"
        );
      })
      .finally(function () {
        form.removeAttribute("data-runner-sending");
        form.removeAttribute("aria-busy");
        buttons.forEach(function (button, index) { button.disabled = disabledStates[index]; });
        options.forEach(function (option) { option.disabled = false; });
      });
  }

  document.addEventListener("submit", submitRunnerForm);

  var activeVocabularyRoundSync;
  window.addEventListener("online", function () { activeVocabularyRoundSync?.(); });
  window.addEventListener("offline", function () { activeVocabularyRoundSync?.(); });

  function initVocabularyRound(root) {
    var round = root.querySelector("[data-course-round]");
    if (!round || round.dataset.ready || !window.crypto?.randomUUID) return;
    var url = round.dataset.syncUrl;
    var storageKey = "deutsch:round:" + url;
    var questions = Array.from(round.querySelectorAll("[data-round-question]"));
    var done = round.querySelector("[data-round-finished]");
    var status = round.querySelector("[data-round-status]");
    var retry = round.querySelector("[data-round-retry]");
    var summary = round.querySelector("[data-round-summary]");
    var steps = round.querySelector("[data-round-steps]");
    var plan = JSON.parse(round.querySelector('script[type="application/json"]').textContent);
    var repaired = new Set(plan.targets);
    var csrf = round.querySelector("[name='csrfmiddlewaretoken']").value;
    var index = 0;
    var answered = false;
    var syncing = false;
    var complete = false;
    var summaryUi;
    var timer;

    function pending() {
      return JSON.parse(localStorage.getItem(storageKey) || "[]");
    }

    function appendRepair(question, choice) {
      // Match the server's ordered candidates, repeated-target guard and two-question tail.
      var repair = plan.repairs[choice.order];
      if (!repair || repaired.has(repair.target) || repaired.size >= plan.limit ||
          question.querySelector("[data-round-correct]").dataset.roundOption === choice.option_id) return;
      var revision = repair.candidates.find(function (candidate) { return !plan.tail.includes(candidate); });
      if (!revision) return;
      var template = round.querySelector('[data-round-repair="' + revision + '"]');
      var step = template.content.firstElementChild.cloneNode(true);
      step.dataset.roundQuestion = Number(questions[questions.length - 1].dataset.roundQuestion) + 1;
      steps.appendChild(step);
      questions.push(step);
      initSpeakButtons(step);
      repaired.add(repair.target);
      plan.tail = plan.tail.concat(revision).slice(-2);
    }

    try {
      var saved = pending();
      if (!Array.isArray(saved)) return;
      // Probe for disabled/quota-limited storage before replacing the online form.
      localStorage.setItem(storageKey, JSON.stringify(saved));
      var byOrder = new Map(saved.map(function (row) { return [row.order, row]; }));
      while (index < questions.length) {
        var savedChoice = byOrder.get(Number(questions[index].dataset.roundQuestion));
        if (!savedChoice) break;
        if (!savedChoice.observation) appendRepair(questions[index], savedChoice);
        index += 1;
      }
    } catch (error) {
      return;
    }

    function localeNumber(number) {
      return number.toLocaleString("fa-IR");
    }

    function showQuestion(focus) {
      questions.forEach(function (question, position) { question.hidden = position !== index; });
      var question = questions[index];
      var lastOrder = Number(questions[questions.length - 1].dataset.roundQuestion);
      var runner = round.closest("#runner-root");
      var progress = runner.querySelector(".progress-track");
      var completed = question ? Number(question.dataset.roundQuestion) - 1 : lastOrder;
      progress.setAttribute("aria-valuemax", lastOrder);
      progress.setAttribute("aria-valuenow", completed);
      progress.querySelector(".progress-fill").style.width = (100 * completed / lastOrder) + "%";
      runner.querySelector(".session-activity-count").textContent = question
        ? "فعالیت " + localeNumber(completed + 1) + " از " + localeNumber(lastOrder)
        : localeNumber(lastOrder) + " فعالیت کامل شد";
      answered = false;
      done.hidden = Boolean(question);
      summary.hidden = !complete || Boolean(question);
      if (!question && showSummary()) return;
      if (focus) {
        var heading = question ? question.querySelector("h2") : done;
        if (heading) {
          heading.setAttribute("tabindex", "-1");
          heading.focus();
        }
        if (question) maybeAutoSpeak(question);
      }
    }

    function schedule(delay) {
      window.clearTimeout(timer);
      timer = window.setTimeout(sync, delay);
    }

    function showSummary() {
      if (!round.isConnected || index < questions.length || !summaryUi?.html) return false;
      return window.deutschApp.swapMain(summaryUi);
    }

    async function sync() {
      window.clearTimeout(timer);
      if (!round.isConnected || syncing) return;
      var batch;
      try {
        batch = pending().slice(0, plan.batch_size);
      } catch (error) {
        status.textContent = "مرورگر اجازهٔ خواندن پاسخ‌های ذخیره‌شده را نمی‌دهد.";
        return;
      }
      if (!batch.length) return;
      if (!navigator.onLine) {
        retry.hidden = true;
        status.textContent = "پاسخ‌ها روی این دستگاه ذخیره‌اند. با وصل‌شدن اینترنت ارسال می‌شوند.";
        return;
      }

      syncing = true;
      retry.hidden = true;
      status.textContent = "در حال ثبت پاسخ‌ها…";
      var controller = new AbortController();
      var timeout = window.setTimeout(function () { controller.abort(); }, 18000);
      try {
        var response = await fetch(url, {
          method: "POST",
          credentials: "same-origin",
          headers: {"Accept": "application/json", "Content-Type": "application/json", "X-CSRFToken": csrf},
          body: JSON.stringify({answers: batch}),
          signal: controller.signal,
        });
        var result = await response.json().catch(function () { return {}; });
        if (!response.ok || !result.ok) {
          if (response.status < 500 && response.status !== 429) {
            status.textContent = (result.error?.message_fa || "راند در سرور در دسترس نیست.")
              + " پاسخ‌های ارسال‌نشده روی این دستگاه محفوظ‌اند.";
            retry.hidden = false;
            return;
          }
          throw new Error("sync failed");
        }
        var accepted = new Set(batch.map(function (row) { return row.idempotency_key; }));
        var remaining = pending().filter(function (row) { return !accepted.has(row.idempotency_key); });
        if (remaining.length) localStorage.setItem(storageKey, JSON.stringify(remaining));
        else localStorage.removeItem(storageKey);
        complete = Boolean(result.data.complete);
        summaryUi = result.ui;
        summary.hidden = !complete || index < questions.length;
        status.textContent = remaining.length ? "پاسخ‌های تازه آمادهٔ ارسال‌اند." : "پاسخ‌ها ثبت شدند.";
        if (!showSummary() && remaining.length) schedule(0);
      } catch (error) {
        status.textContent = "ثبت پاسخ‌ها طول کشید. پاسخ‌ها روی این دستگاه محفوظ‌اند.";
        retry.hidden = false;
        schedule(12000);
      } finally {
        window.clearTimeout(timeout);
        syncing = false;
      }
    }

    round.addEventListener("toggle", function (event) {
      if (event.target.matches("[data-round-transcript]") && event.target.open) {
        event.target.dataset.used = "1";
      }
    }, true);

    round.addEventListener("click", function (event) {
      var button = event.target.closest("button");
      if (!button) return;
      if (button === retry) {
        sync();
        return;
      }
      if (button.hasAttribute("data-round-next")) {
        if (answered) {
          index += 1;
          showQuestion(true);
          if (index === questions.length) schedule(0);
        }
        return;
      }
      var observation = button.hasAttribute("data-round-observe");
      if ((!observation && !button.hasAttribute("data-round-option")) || answered) return;
      var question = questions[index];
      var order = Number(question.dataset.roundQuestion);
      var transcript = question.querySelector("[data-round-transcript]");
      var choice;
      try {
        var queued = pending();
        choice = queued.find(function (row) { return row.order === order; });
        if (!choice) {
          choice = {order: order, idempotency_key: window.crypto.randomUUID()};
          if (observation) choice.observation = true;
          else {
            choice.option_id = button.dataset.roundOption;
            choice.used_transcript = Boolean(transcript && (transcript.open || transcript.dataset.used));
          }
          localStorage.setItem(storageKey, JSON.stringify(queued.concat(choice)));
        }
      } catch (error) {
        status.textContent = "ذخیرهٔ پاسخ روی دستگاه ممکن نشد. دوباره تلاش کن.";
        return;
      }
      stopSessionAudio();
      status.textContent = "پیشرفت روی این دستگاه ذخیره شد.";
      schedule(900);
      if (observation) {
        index += 1;
        showQuestion(true);
        if (index === questions.length) schedule(0);
        return;
      }
      answered = true;
      appendRepair(question, choice);
      var correct = question.querySelector("[data-round-correct]");
      var isCorrect = correct.dataset.roundOption === choice.option_id;
      var selected = question.querySelector('[data-round-option="' + choice.option_id + '"]');
      question.querySelectorAll("[data-round-option]").forEach(function (option) { option.disabled = true; });
      correct.classList.replace("btn-ghost", "btn-primary");
      question.querySelector("[data-round-result]").textContent = isCorrect
        ? (choice.used_transcript ? "درست بود، با کمک متن." : "درست بود.")
        : "پاسخ درست نبود. گزینهٔ درست مشخص شده است.";
      question.querySelector("[data-round-feedback]").hidden = false;
      question.querySelector("[data-round-explanation]").textContent = selected.dataset.roundNote;
      var next = question.querySelector("[data-round-next]");
      next.textContent = index + 1 === questions.length ? "پایان راند"
        : questions[index + 1].hasAttribute("data-round-card") ? "ادامه" : "سؤال بعد";
      next.focus();
    });

    round.dataset.ready = "1";
    round.parentElement.querySelector("[data-vocabulary-round-fallback]").hidden = true;
    round.hidden = false;
    showQuestion(false);
    activeVocabularyRoundSync = sync;
    schedule(0);
  }
  var pointerOption = null;
  function optionAt(node) {
    var row = node.closest("label.option-row");
    return row && row.querySelector("input[type='radio'][name='option_id']");
  }
  document.addEventListener("pointerdown", function (event) {
    pointerOption = optionAt(event.target);
  });
  document.addEventListener("click", function (event) {
    var option = optionAt(event.target);
    var form = option && option.form;
    if (!form || !(event.detail || pointerOption === option)
        || !form.matches("[data-runner-form][data-answer-type='option']") || !form.requestSubmit) return;
    pointerOption = null;
    window.requestAnimationFrame(function () {
      if (option.checked && !option.disabled && option.isConnected) form.requestSubmit();
    });
  });

  function clearFieldErrors(form) {
    form.querySelectorAll("[data-ajax-error-for]").forEach(function (node) {
      node.remove();
    });
    form.querySelectorAll("[data-ajax-describedby]").forEach(function (field) {
      var previous = field.getAttribute("data-ajax-describedby");
      if (previous) field.setAttribute("aria-describedby", previous);
      else field.removeAttribute("aria-describedby");
      field.removeAttribute("data-ajax-describedby");
      field.removeAttribute("aria-invalid");
    });
  }

  function showFieldErrors(form, errors) {
    clearFieldErrors(form);
    var firstField = null;
    Object.keys(errors || {}).forEach(function (name) {
      var messages = Array.isArray(errors[name]) ? errors[name] : [errors[name]];
      var fields = Array.from(form.querySelectorAll("input, select, textarea")).filter(function (field) {
        return field.name === name;
      });
      fields.forEach(function (field, index) {
        if (!firstField) firstField = field;
        field.setAttribute("aria-invalid", "true");
        if (!field.hasAttribute("data-ajax-describedby")) {
          field.setAttribute("data-ajax-describedby", field.getAttribute("aria-describedby") || "");
        }
        var errorId = "ajax-error-" + name.replace(/[^a-zA-Z0-9_-]/g, "-");
        var described = (field.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean);
        described.push(errorId);
        field.setAttribute("aria-describedby", described.join(" "));
        if (index === 0) {
          var node = document.createElement("p");
          node.className = "form-error";
          node.id = errorId;
          node.setAttribute("data-ajax-error-for", name);
          node.textContent = messages.join(" ");
          field.insertAdjacentElement("afterend", node);
        }
      });
    });
    if (firstField) firstField.focus();
  }

  function submitAjaxForm(event) {
    var form = event.target;
    if (!form || !form.hasAttribute("data-ajax-form") || form.hasAttribute("data-runner-form")) return;
    var api = form.getAttribute("data-api");
    if (!api) return;
    event.preventDefault();
    if (form.getAttribute("data-ajax-sending") === "1") return;
    var fromNavigation = navigationSequence;

    var payload = {};
    new FormData(form).forEach(function (value, key) {
      if (key !== "csrfmiddlewaretoken") payload[key] = value;
    });
    var buttons = Array.from(form.querySelectorAll("button[type='submit'], button:not([type])"));
    var states = buttons.map(function (button) {
      return { disabled: button.disabled, html: button.innerHTML };
    });
    var controller = new AbortController();
    var timeout = window.setTimeout(function () { controller.abort(); }, 15000);

    clearFieldErrors(form);
    form.setAttribute("data-ajax-sending", "1");
    form.setAttribute("aria-busy", "true");
    buttons.forEach(function (button) {
      if (button.disabled) return;
      button.disabled = true;
      button.textContent = "در حال ارسال…";
    });

    return fetch(api, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-CSRFToken": window.deutschApp.csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })
      .then(function (response) {
        return response.json().catch(function () {
          throw new Error("invalid response");
        }).then(function (body) {
          if (!form.isConnected || fromNavigation !== navigationSequence) return;
          if (!response.ok || !body || !body.ok) {
            if (body && body.error) showFieldErrors(form, body.error.field_errors);
            var message = body && body.error ? body.error.message_fa : "";
            var failure = new Error(message || "درخواست انجام نشد؛ دوباره تلاش کن.");
            failure.userMessage = message || "درخواست انجام نشد؛ دوباره تلاش کن.";
            throw failure;
          }
          if (body.message_fa) window.deutschApp.toast(body.message_fa, "success");
          if (body.ui && body.ui.html && window.deutschApp.swapMain(body.ui, body.redirect)) return;
          if (body.redirect) return window.deutschApp.navigateTo(body.redirect);
        });
      })
      .catch(function (error) {
        if (!form.isConnected || fromNavigation !== navigationSequence) return;
        var message = error && error.name === "AbortError"
          ? "زمان درخواست تمام شد؛ دوباره تلاش کن."
          : "ارتباط برقرار نشد؛ دوباره تلاش کن.";
        window.deutschApp.toast(error && error.userMessage ? error.userMessage : message, "error");
      })
      .finally(function () {
        window.clearTimeout(timeout);
        form.removeAttribute("data-ajax-sending");
        form.removeAttribute("aria-busy");
        buttons.forEach(function (button, index) {
          button.disabled = states[index].disabled;
          button.innerHTML = states[index].html;
        });
      });
  }

  document.addEventListener("submit", submitAjaxForm);

  var main = document.getElementById("main");
  var progress = document.getElementById("ajax-progress");
  var navigationSequence = 0;
  var navigationRequest = null;

  function csrfToken() {
    var input = document.querySelector("input[name='csrfmiddlewaretoken']");
    if (input) return input.value;
    var match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function setNav(navKey) {
    document.body.classList.toggle("session-page", navKey === "runner");
    document.querySelectorAll("a[data-nav-key]").forEach(function (link) {
      if (link.getAttribute("data-nav-key") === navKey) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
  }

  function showLoading(on) {
    if (progress) progress.hidden = !on;
    if (main) main.setAttribute("aria-busy", on ? "true" : "false");
  }

  function toast(text, level) {
    var region = document.getElementById("toast-region");
    if (!region || !text) return;
    var node = document.createElement("div");
    var safeLevel = level === "error" || level === "success" ? level : "info";
    var timer = null;
    node.className = "toast toast-" + safeLevel;
    node.setAttribute("role", "status");
    node.textContent = text;
    var close = document.createElement("button");
    close.type = "button";
    close.className = "toast-close";
    close.setAttribute("aria-label", "بستن پیام");
    close.textContent = "×";
    close.addEventListener("click", function () { node.remove(); });
    node.appendChild(close);

    function stopTimer() {
      if (timer !== null) window.clearTimeout(timer);
      timer = null;
    }
    function startTimer() {
      stopTimer();
      timer = window.setTimeout(function () { node.remove(); }, 6000);
    }
    node.addEventListener("mouseenter", stopTimer);
    node.addEventListener("mouseleave", startTimer);
    node.addEventListener("focusin", stopTimer);
    node.addEventListener("focusout", function (event) {
      if (!node.contains(event.relatedTarget)) startTimer();
    });
    region.appendChild(node);
    startTimer();
    return node;
  }

  function swapMain(payload, url) {
    if (!main || !payload || typeof payload.html !== "string" || !payload.html) return false;
    main.dispatchEvent(new Event("deutsch:beforepagechange", { bubbles: true }));
    stopSessionAudio();
    main.innerHTML = payload.html;
    if (payload.title) document.title = payload.title;
    if (payload.nav_key) setNav(payload.nav_key);
    if (url && new URL(url, window.location.href).href !== window.location.href) {
      window.history.pushState({ url: url }, "", url);
    }
    var hash = window.location.hash.slice(1);
    var fragment = hash ? document.getElementById(hash) : null;
    if (fragment) {
      var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      fragment.scrollIntoView({ block: "start", behavior: reduceMotion ? "instant" : "smooth" });
    }
    else window.scrollTo({ top: 0, behavior: "instant" });
    main.focus({ preventScroll: true });
    window.deutschApp.initAll(main);
    main.dispatchEvent(new Event("deutsch:pagechange", { bubbles: true }));
    return true;
  }

  function navigateTo(url, options) {
    options = options || {};
    var target = new URL(url, window.location.href);
    target.searchParams.delete("partial");
    url = target.href;
    var requestId = ++navigationSequence;
    if (navigationRequest) navigationRequest.abort();
    var request = new AbortController();
    navigationRequest = request;
    target.searchParams.set("partial", "1");
    showLoading(true);
    return fetch(target.toString(), {
      headers: {
        "Accept": "application/json",
        "X-Requested-With": "XMLHttpRequest",
      },
      credentials: "same-origin",
      signal: request.signal,
    })
      .then(function (response) {
        if (!response.ok) throw new Error("partial failed");
        return response.json();
      })
      .then(function (body) {
        if (requestId !== navigationSequence) return;
        if (!body.ok || !swapMain(body.data, options.push === false ? null : url)) {
          throw new Error("partial error");
        }
      })
      .catch(function () {
        if (requestId !== navigationSequence) return;
        if (!navigator.onLine) return;
        toast("بارگذاری بخش صفحه انجام نشد؛ صفحه به‌صورت کامل باز می‌شود.", "error");
        window.location.assign(url);
      })
      .finally(function () {
        if (requestId === navigationSequence) {
          navigationRequest = null;
          showLoading(false);
        }
      });
  }

  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (event.defaultPrevented || !form.matches("form[data-ajax-search][method='get']")) return;
    var url = new URL(form.action);
    url.search = new URLSearchParams(new FormData(form)).toString();
    event.preventDefault();
    navigateTo(url.href);
  });

  function isInternalLink(anchor) {
    if (!anchor || !anchor.getAttribute("href") || anchor.getAttribute("href").startsWith("#")) return false;
    if (anchor.target === "_blank" || anchor.hasAttribute("download")) return false;
    if (anchor.origin !== window.location.origin) return false;
    var path = anchor.pathname;
    if (path.startsWith("/api/") || path.startsWith("/admin/") || path.startsWith("/static/")
        || path.startsWith("/media/") || path === "/settings/export/") return false;
    if (path.startsWith("/accounts/")) return false;
    return true;
  }

  document.addEventListener("click", function (event) {
    if (event.target && typeof event.target.closest === "function") {
      var clickedMenu = event.target.closest(".user-menu");
      document.querySelectorAll(".user-menu[open]").forEach(function (menu) {
        if (menu !== clickedMenu || event.target.closest(".menu-panel a")) menu.open = false;
      });
    }
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!event.target || typeof event.target.closest !== "function") return;
    var anchor = event.target.closest("a[href]");
    if (!anchor || !isInternalLink(anchor)) return;
    event.preventDefault();
    navigateTo(anchor.href);
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape" || !event.target.closest) return;
    var menu = event.target.closest("details.user-menu[open], details.session-menu[open]");
    if (!menu) return;
    menu.open = false;
    menu.querySelector("summary").focus();
  });

  window.addEventListener("popstate", function () {
    navigateTo(window.location.href, { push: false });
  });

  window.addEventListener("pagehide", stopSessionAudio);
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") stopSessionAudio();
  });

  function initSpeakButtons(root) {
    if (!ttsSupported()) {
      var html = document.documentElement;
      if (html && html.classList) html.classList.add("no-tts");
      var note = document.querySelector("[data-vocab-tts-note]");
      if (note) note.hidden = false;
      return;
    }
    root.querySelectorAll("[data-speak][hidden]").forEach(function (btn) {
      btn.hidden = false;
    });
  }

  function ttsSupported() {
    return "speechSynthesis" in window && typeof window.SpeechSynthesisUtterance === "function";
  }

  var germanVoice = null;
  var activeSpeakButton = null;
  var ttsPrefs = { autoplay: false, rate: 0.9, voiceName: "" };
  var ttsVoiceListenerBound = false;

  function audioMuted() {
    try {
      return window.localStorage.getItem("deutsch:audio-muted") === "1";
    } catch (error) {
      return false;
    }
  }

  function setAudioMuted(muted) {
    try {
      window.localStorage.setItem("deutsch:audio-muted", muted ? "1" : "0");
    } catch (error) {
      // storage unavailable (private mode); the toggle still works per page
    }
  }

  function stopSessionAudio() {
    document.querySelectorAll("audio").forEach(function (audio) {
      try { audio.pause(); } catch (error) { /* not playing */ }
    });
    if ("speechSynthesis" in window) {
      try { window.speechSynthesis.cancel(); } catch (error) { /* unsupported */ }
    }
    if (activeSpeakButton) {
      activeSpeakButton.setAttribute("aria-pressed", "false");
      activeSpeakButton = null;
    }
  }

  function applyAudioToggleState() {
    var muted = audioMuted();
    document.querySelectorAll("[data-audio-toggle]").forEach(function (button) {
      button.setAttribute("aria-pressed", muted ? "true" : "false");
      button.setAttribute("aria-label", muted ? "روشن کردن صدا" : "قطع صدا");
      button.title = muted ? "روشن کردن صدا" : "قطع صدا";
      var on = button.querySelector("[data-audio-on]");
      var off = button.querySelector("[data-audio-off]");
      if (on) on.hidden = muted;
      if (off) off.hidden = !muted;
    });
  }

  function initAudioToggle(root) {
    root.querySelectorAll("[data-audio-toggle]").forEach(function (button) {
      if (button.dataset.audioToggleBound === "1") return;
      button.dataset.audioToggleBound = "1";
      button.addEventListener("click", function () {
        var muted = !audioMuted();
        setAudioMuted(muted);
        if (muted) stopSessionAudio();
        applyAudioToggleState();
      });
    });
    applyAudioToggleState();
  }

  function armAudioFallback(audio) {
    if (audio.parentNode && audio.parentNode.querySelector("[data-audio-cta]")) return;
    var button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-secondary btn-sm audio-cta";
    button.setAttribute("data-audio-cta", "");
    button.textContent = "پخش صدا";
    button.addEventListener("click", function () {
      var attempt = audio.play();
      button.remove();
      if (attempt && typeof attempt.catch === "function") attempt.catch(function () {});
    });
    audio.insertAdjacentElement("afterend", button);
    var unlock = function (event) {
      if (event && event.target && event.target.closest && event.target.closest("[data-audio-cta]")) {
        document.removeEventListener("pointerdown", unlock, true);
        document.removeEventListener("keydown", unlock, true);
        return;
      }
      document.removeEventListener("pointerdown", unlock, true);
      document.removeEventListener("keydown", unlock, true);
      stopSessionAudio();
      var attempt = audio.play();
      if (attempt && typeof attempt.then === "function") {
        attempt.then(function () { button.remove(); }).catch(function () {});
      } else {
        button.remove();
      }
    };
    document.addEventListener("pointerdown", unlock, true);
    document.addEventListener("keydown", unlock, true);
  }

  function initAutoplayAudio(root) {
    if (audioMuted()) return;
    var audio = root.querySelector("audio[data-autoplay-audio]");
    if (!audio || audio.dataset.autoplayStarted === "1") return;
    audio.dataset.autoplayStarted = "1";
    if ("speechSynthesis" in window) {
      try { window.speechSynthesis.cancel(); } catch (error) { /* unsupported */ }
    }
    var attempt = audio.play();
    if (attempt && typeof attempt.catch === "function") {
      attempt.catch(function () { armAudioFallback(audio); });
    }
  }

  function readTtsPrefs() {
    var body = document.body;
    if (!body) return;
    ttsPrefs.autoplay = body.getAttribute("data-tts-autoplay") === "1";
    var rate = parseFloat(body.getAttribute("data-tts-rate") || "0.9");
    ttsPrefs.rate = isNaN(rate) ? 0.9 : rate;
    ttsPrefs.voiceName = body.getAttribute("data-tts-voice") || "";
  }

  function germanVoices() {
    if (!ttsSupported()) return [];
    return (window.speechSynthesis.getVoices() || []).filter(function (voice) {
      return /^de([-_]|$)/i.test(voice.lang);
    });
  }

  function refreshGermanVoice() {
    if (!ttsSupported()) return;
    var voices = germanVoices();
    var preferred = ttsPrefs.voiceName
      ? voices.find(function (voice) { return voice.name === ttsPrefs.voiceName; })
      : null;
    germanVoice = preferred || voices[0] || null;
  }

  function initTtsPreferences(root) {
    readTtsPrefs();
    var select = root.querySelector("[data-tts-voice-select]");
    if (select) {
      var form = select.form;
      var hidden = form ? form.querySelector("input[name='tts_voice_name']") : null;
      var fill = function () {
        var current = hidden ? hidden.value : ttsPrefs.voiceName;
        while (select.options.length > 1) select.remove(1);
        germanVoices().forEach(function (voice) {
          var option = document.createElement("option");
          option.value = voice.name;
          option.textContent = voice.name + " (" + voice.lang + ")";
          select.appendChild(option);
        });
        if (current) select.value = current;
      };
      fill();
      if (!ttsVoiceListenerBound && "speechSynthesis" in window) {
        ttsVoiceListenerBound = true;
        window.speechSynthesis.addEventListener("voiceschanged", function () {
          fill();
          refreshGermanVoice();
        });
      }
      select.addEventListener("change", function () {
        ttsPrefs.voiceName = select.value;
        if (hidden) hidden.value = select.value;
        refreshGermanVoice();
      });
    }
    refreshGermanVoice();
    maybeAutoSpeak(root);
  }

  function maybeAutoSpeak(root) {
    if (!ttsSupported()) return;
    var inSession = !!(root.id === "runner-root" || root.querySelector("#runner-root")
      || document.getElementById("runner-root"));
    if (inSession ? audioMuted() : !ttsPrefs.autoplay) return;
    if (root.querySelector("[data-autoplay-audio]")) return;
    var element = Array.from(root.querySelectorAll("[data-speak-auto]")).find(function (candidate) {
      return !candidate.parentElement.closest("[hidden]");
    });
    if (!element || element.getAttribute("data-spoken") === "1") return;
    element.setAttribute("data-spoken", "1");
    document.querySelectorAll("audio").forEach(function (audio) {
      try { audio.pause(); } catch (error) { /* not playing */ }
    });
    speakGerman(element.getAttribute("data-speak-auto") || element.textContent.trim(), null);
  }

  function speakGerman(text, button, requestedRate) {
    if (!ttsSupported() || !text) return;
    window.speechSynthesis.cancel();
    if (activeSpeakButton) activeSpeakButton.setAttribute("aria-pressed", "false");
    var utterance = new window.SpeechSynthesisUtterance(text);
    utterance.lang = "de-DE";
    if (germanVoice) utterance.voice = germanVoice;
    var rate = requestedRate;
    if (!rate && button) rate = parseFloat(button.getAttribute("data-speak-rate") || "");
    utterance.rate = rate || ttsPrefs.rate || (text.trim().split(/\s+/).length > 5 ? 0.92 : 0.82);
    utterance.pitch = 1;
    activeSpeakButton = button || null;
    if (button) button.setAttribute("aria-pressed", "true");
    utterance.onend = utterance.onerror = function () {
      if (activeSpeakButton === button && button) button.setAttribute("aria-pressed", "false");
    };
    window.speechSynthesis.speak(utterance);
  }

  document.addEventListener("click", function (event) {
    if (!event.target || typeof event.target.closest !== "function") return;
    var button = event.target.closest("[data-speak]");
    if (!button) return;
    event.preventDefault();
    speakGerman(button.getAttribute("data-speak"), button);
  });

  if (ttsSupported()) {
    refreshGermanVoice();
    if (typeof window.speechSynthesis.addEventListener === "function") {
      window.speechSynthesis.addEventListener("voiceschanged", refreshGermanVoice);
    }
  }

  function initVocabularyFilter(root) {
    var form = root.querySelector("[data-vocab-filter-form]");
    if (!form || form.getAttribute("data-filter-bound") === "1") return;
    form.setAttribute("data-filter-bound", "1");
    var search = form.querySelector("[data-vocab-search]");
    var chapter = form.querySelector("[data-vocab-chapter]");
    var count = root.querySelector("[data-vocab-count]");

    function applyFilter() {
      var query = search ? search.value.trim().toLowerCase() : "";
      var chapterValue = chapter ? chapter.value : "";
      var visible = 0;
      root.querySelectorAll("[data-vocab-chapter-section]").forEach(function (section) {
        var sectionVisible = 0;
        var chapterMatches = !chapterValue || section.id === "chapter-" + chapterValue;
        section.querySelectorAll("[data-vocab-entry]").forEach(function (entry) {
          var haystack = (entry.getAttribute("data-search") || "").toLowerCase();
          var show = chapterMatches && (!query || haystack.indexOf(query) >= 0);
          entry.hidden = !show;
          if (show) sectionVisible += 1;
        });
        section.hidden = sectionVisible === 0;
        visible += sectionVisible;
      });
      if (count) {
        var suffix = query ? " برای «" + (search ? search.value.trim() : "") + "»" : "";
        count.textContent = visible.toLocaleString("fa-IR") + " واژه" + suffix;
      }
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      applyFilter();
    });
    if (search) search.addEventListener("input", applyFilter);
    if (chapter) chapter.addEventListener("change", applyFilter);
  }

  function initOfflineBanner() {
    var banner = document.getElementById("offline-banner");
    if (!banner || banner.dataset.bound) return;
    banner.dataset.bound = "1";
    var checking = false;
    var recheckTimer = null;
    function show(offline) {
      banner.hidden = !offline;
      if (offline && !recheckTimer) {
        // navigator.onLine is unreliable (VPNs, captive portals, some
        // Android WebViews report false while requests succeed), so while
        // the banner is up we keep verifying against the server and hide
        // it as soon as a request gets through.
        recheckTimer = window.setInterval(verify, 15000);
      } else if (!offline && recheckTimer) {
        window.clearInterval(recheckTimer);
        recheckTimer = null;
      }
    }
    function verify() {
      if (checking) return;
      checking = true;
      fetch("/healthz/", { method: "GET", cache: "no-store", credentials: "same-origin" })
        .then(function (response) { show(!response.ok); })
        .catch(function () { show(true); })
        .finally(function () { checking = false; });
    }
    function sync() {
      if (navigator.onLine) {
        show(false);
      } else {
        // Do not trust onLine=false alone: confirm with a real request
        // before telling the learner their answers may not be saved.
        verify();
      }
    }
    window.addEventListener("online", sync);
    window.addEventListener("offline", sync);
    sync();
  }

  function initTranscriptHelp(root) {
    root.querySelectorAll("details[data-transcript]").forEach(function (details) {
      details.addEventListener("toggle", function () {
        if (!details.open) return;
        var scope = details.closest(".card") || document;
        var flag = scope.querySelector("[data-transcript-flag]");
        if (flag) flag.value = "1";
      });
    });
  }

  function aiRequest(url, payload, output, button) {
    if (!output) return Promise.resolve();
    output.hidden = false;
    output.textContent = "در حال نوشتن…";
    if (button) button.disabled = true;
    var controller = new AbortController();
    var timer = window.setTimeout(function () { controller.abort(); }, 35000);
    return fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })
      .then(function (response) {
        return response.json().catch(function () { throw new Error("invalid response"); });
      })
      .then(function (body) {
        if (!body || !body.ok) {
          var message = body && body.error ? body.error.message_fa : "درخواست هوش مصنوعی انجام نشد.";
          throw new Error(message);
        }
        renderAi(body.data, output);
      })
      .catch(function (error) {
        output.textContent = error && error.name === "AbortError"
          ? "پاسخ هوش مصنوعی دیر رسید؛ دوباره تلاش کن."
          : (error && error.message) || "درخواست هوش مصنوعی انجام نشد.";
      })
      .finally(function () {
        window.clearTimeout(timer);
        if (button) button.disabled = false;
      });
  }

  function aiLine(tag, text, className, dir) {
    var element = document.createElement(tag);
    if (className) element.className = className;
    if (dir) element.setAttribute("dir", dir);
    element.textContent = text || "";
    return element;
  }

  function renderAi(data, output) {
    output.textContent = "";
    output.appendChild(aiLine("p", "تولیدشده با هوش مصنوعی", "text-xs faint"));
    if (data.explanation_fa) {
      output.appendChild(aiLine("p", "چرا؟", "font-semibold mt-1"));
      output.appendChild(aiLine("p", data.explanation_fa));
      if (data.micro_drill_fa) {
        output.appendChild(aiLine("p", "ریزتمرین: " + data.micro_drill_fa, "mt-1"));
      }
      (data.examples || []).forEach(function (item) {
        var line = document.createElement("p");
        line.className = "mt-1";
        var de = aiLine("span", item.de, "de", "ltr");
        line.appendChild(de);
        if (item.fa) line.appendChild(document.createTextNode(" — " + item.fa));
        output.appendChild(line);
      });
    } else if (data.corrected_de) {
      output.appendChild(aiLine("p", "نسخهٔ اصلاح‌شده:", "font-semibold mt-1"));
      output.appendChild(aiLine("p", data.corrected_de, "de", "ltr"));
      (data.changes || []).forEach(function (change) {
        output.appendChild(aiLine("p", (change.from || "") + " → " + (change.to || "") + " — " + (change.reason_fa || ""), "mt-1"));
      });
      if (data.rewrite_task_fa) output.appendChild(aiLine("p", "بازنویسی: " + data.rewrite_task_fa, "mt-1"));
    } else if (data.summary_fa) {
      output.appendChild(aiLine("p", data.summary_fa));
    } else if (data.answer_fa) {
      output.appendChild(aiLine("p", data.answer_fa));
    } else {
      output.appendChild(aiLine("p", "پاسخ قابل نمایشی برنگشت.", "muted"));
    }
  }

  function initStudyAudio(root) {
    root.querySelectorAll("audio[data-study-audio]").forEach(function (audio) {
      if (audio.dataset.enhanced) return;
      audio.dataset.enhanced = "1";
      var tools = document.createElement("div");
      tools.className = "flex gap-2 mt-1 flex-wrap";
      var speedButtons = [];
      [["۰٫۷×", 0.7], ["۱×", 1]].forEach(function (pair) {
        var button = document.createElement("button");
        button.type = "button";
        button.className = "btn btn-ghost btn-sm";
        button.textContent = pair[0];
        button.setAttribute("aria-pressed", pair[1] === 1 ? "true" : "false");
        button.addEventListener("click", function () {
          audio.preservesPitch = true;
          audio.playbackRate = pair[1];
          speedButtons.forEach(function (item) {
            item.classList.remove("is-active");
            item.setAttribute("aria-pressed", "false");
          });
          button.classList.add("is-active");
          button.setAttribute("aria-pressed", "true");
        });
        tools.appendChild(button);
        speedButtons.push(button);
      });
      var loop = document.createElement("button");
      loop.type = "button";
      loop.className = "btn btn-ghost btn-sm";
      loop.textContent = "تکرار";
      loop.setAttribute("aria-pressed", "false");
      loop.addEventListener("click", function () {
        audio.loop = !audio.loop;
        loop.setAttribute("aria-pressed", audio.loop ? "true" : "false");
        loop.classList.toggle("is-active", audio.loop);
      });
      tools.appendChild(loop);
      audio.parentNode.insertBefore(tools, audio.nextSibling);
    });
  }

  function initErrorSummary(root) {
    root.querySelectorAll("[data-ai-error-summary]").forEach(function (wrap) {
      var button = wrap.querySelector("[data-ai-error-summary-button]");
      var output = wrap.querySelector("[data-ai-error-summary-output]");
      var sessionId = wrap.getAttribute("data-session-id");
      if (!button || !output || !sessionId) return;
      button.addEventListener("click", function () {
        aiRequest(
          "/api/v1/ai/error-summary/",
          { session_id: sessionId },
          output,
          button
        );
      });
    });
  }

  function initWeeklySummary(root) {
    root.querySelectorAll("[data-ai-weekly-summary]").forEach(function (wrap) {
      var button = wrap.querySelector("[data-ai-weekly-summary-button]");
      var output = wrap.querySelector("[data-ai-weekly-summary-output]");
      if (!button || !output) return;
      button.addEventListener("click", function () {
        aiRequest("/api/v1/ai/weekly-summary/", {}, output, button);
      });
    });
  }

  function initNightSummary(root) {
    root.querySelectorAll("[data-ai-night-summary]").forEach(function (wrap) {
      var button = wrap.querySelector("[data-ai-night-summary-button]");
      var output = wrap.querySelector("[data-ai-night-summary-output]");
      var sessionId = wrap.getAttribute("data-session-id");
      if (!button || !output || !sessionId) return;
      button.addEventListener("click", function () {
        aiRequest(
          "/api/v1/ai/night-summary/",
          { session_id: sessionId },
          output,
          button
        );
      });
    });
  }

  function initTeacherDrawer(root) {
    root.querySelectorAll("[data-ai-drawer]").forEach(function (drawer) {
      var lessonId = drawer.getAttribute("data-lesson-id");
      var output = drawer.querySelector("[data-ai-drawer-output]");
      if (!output || !lessonId) return;
      // Tap-only preset questions: the learner never types.
      drawer.querySelectorAll("[data-ai-preset]").forEach(function (button) {
        button.addEventListener("click", function () {
          aiRequest(
            "/api/v1/ai/ask/",
            { context_type: "lesson", context_id: lessonId, question: button.dataset.aiPreset },
            output,
            button
          );
        });
      });
    });
  }

  function initAiActions(root) {
    root.querySelectorAll("[data-ai-panel]").forEach(function (panel) {
      var activityId = panel.getAttribute("data-activity-id");
      var output = panel.querySelector("[data-ai-output]");
      var explain = panel.querySelector("[data-ai-explain]");
      if (explain) {
        explain.addEventListener("click", function () {
          aiRequest("/api/v1/ai/explain/", { activity_id: activityId }, output, explain);
        });
      }
      var writing = panel.querySelector("[data-ai-writing]");
      if (writing) {
        writing.addEventListener("click", function () {
          aiRequest("/api/v1/ai/writing/", { activity_id: activityId }, output, writing);
        });
      }
      var askButton = panel.querySelector("[data-ai-ask]");
      var question = panel.querySelector("[data-ai-question]");
      if (askButton && question) {
        askButton.addEventListener("click", function () {
          var text = question.value.trim();
          if (!text) {
            output.hidden = false;
            output.textContent = "اول سؤالت را بنویس.";
            return;
          }
          aiRequest(
            "/api/v1/ai/ask/",
            { context_type: "exercise", context_id: activityId, question: text },
            output,
            askButton
          );
        });
      }
    });
    var testButton = root.querySelector("[data-ai-test]");
    if (testButton) {
      testButton.addEventListener("click", function () {
        var result = document.querySelector("[data-ai-test-result]");
        if (result) result.textContent = "در حال تست…";
        testButton.disabled = true;
        var controller = new AbortController();
        var timer = window.setTimeout(function () { controller.abort(); }, 35000);
        fetch("/api/v1/ai/test/", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken(),
            "X-Requested-With": "XMLHttpRequest",
          },
          body: "{}",
          signal: controller.signal,
        })
          .then(function (response) {
            return response.json().catch(function () { throw new Error("invalid response"); });
          })
          .then(function (body) {
            if (!body || !body.ok) {
              var message = body && body.error ? body.error.message_fa : "تست اتصال ناموفق بود.";
              throw new Error(message);
            }
            if (result) {
              result.textContent = "اتصال برقرار است؛ پاسخ در " + body.data.latency_ms + " میلی‌ثانیه.";
            }
          })
          .catch(function (error) {
            if (result) {
              result.textContent = error && error.name === "AbortError"
                ? "تست به پایان نرسید؛ دوباره تلاش کن."
                : (error && error.message) || "تست اتصال ناموفق بود.";
            }
          })
          .finally(function () {
            window.clearTimeout(timer);
            testButton.disabled = false;
          });
      });
    }
  }

  function initAutopresent(root) {
    var form = root.querySelector("form[data-autopresent]");
    if (!form) return;
    if (form.closest("[data-vocabulary-round-fallback][hidden]")) return;
    if (form.dataset.autopresentStarted) return;
    form.dataset.autopresentStarted = "1";
    window.setTimeout(function () {
      if (!form.isConnected || form.closest("[data-vocabulary-round-fallback][hidden]")) return;
      if (form.requestSubmit) form.requestSubmit();
      else form.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    }, 60);
  }

  function initPilotCheck(root) {
    root.querySelectorAll("[data-pilot-check]").forEach(function (group) {
      if (group.dataset.bound) return;
      group.dataset.bound = "1";
      var card = group.closest(".card") || document;
      var feedback = card.querySelector("[data-pilot-feedback]");
      var explanation = card.querySelector("[data-pilot-explanation]");
      var continueBtn = card.querySelector(".action-bar button[type='submit']");
      // The explanation stays hidden until the learner commits to an
      // option; Continue unlocks only after a correct choice (retrying a
      // wrong pick is part of the check, not a punishment).
      if (continueBtn) continueBtn.disabled = true;
      group.addEventListener("click", function (event) {
        var btn = event.target.closest("[data-pilot-option]");
        if (!btn || btn.disabled) return;
        var correct = btn.dataset.correct === "1";
        group.querySelectorAll("[data-pilot-option]").forEach(function (option) {
          option.setAttribute("aria-pressed", option === btn ? "true" : "false");
        });
        btn.classList.toggle("is-correct", correct);
        btn.classList.toggle("is-wrong", !correct);
        if (feedback) {
          feedback.hidden = false;
          feedback.textContent = correct
            ? "درست است. آفرین!"
            : "این گزینه درست نیست؛ یک بار دیگر از گفت‌وگو پیدا کن.";
          feedback.className = "text-sm mt-2 " + (correct ? "pilot-ok" : "pilot-wrong");
        }
        if (correct) {
          group.querySelectorAll("[data-pilot-option]").forEach(function (option) {
            option.disabled = true;
          });
          if (explanation) explanation.hidden = false;
          if (continueBtn) continueBtn.disabled = false;
        } else {
          btn.disabled = true;
        }
      });
    });
  }

  function initAll(root) {
    root = root || document;
    initPilotCheck(root);
    initVocabularyRound(root);
    initAutopresent(root);
    initReorderWidgets(root);
    initUmlautKeys(root);
    initThemeToggle(root);
    initPasswordToggle(root);
    initTwoStepConfirm(root);
    initFeedbackFocus(root);
    initSpeakButtons(root);
    initStudyAudio(root);
    initAutoplayAudio(root);
    initAudioToggle(root);
    initTtsPreferences(root);
    initAiActions(root);
    initNightSummary(root);
    initWeeklySummary(root);
    initErrorSummary(root);
    initTeacherDrawer(root);
    initVocabularyFilter(root);
    initBusyState();
    initOfflineBanner();
    window.initSpeakingRecorder?.(root);
    initTranscriptHelp(root);
  }

  window.deutschApp = {
    navigateTo: navigateTo,
    initAll: initAll,
    toast: toast,
    csrfToken: csrfToken,
    swapMain: swapMain,
  };

  document.addEventListener("DOMContentLoaded", function () {
    window.deutschApp.initAll(document);
  });
})();
