import shutil
import subprocess
import uuid
from datetime import timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.learning import services
from apps.reviews.models import ReviewCard
from tests.test_learning_flow import _answer_for
from tests.test_reviews import _review_answer, finished_lesson_session


class RunnerForms(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "form":
            self.current = {"attrs": values, "inputs": [], "buttons": []}
        elif self.current is not None and tag == "input":
            self.current["inputs"].append(values)
        elif self.current is not None and tag == "button":
            self.current["buttons"].append(values)

    def handle_endtag(self, tag):
        if tag == "form" and self.current is not None:
            self.forms.append(self.current)
            self.current = None


def _runner_html(client, session_id):
    response = client.get(reverse("learning:runner", args=[session_id]), {"partial": 1})
    assert response.status_code == 200
    return response.json()["data"]["html"]


def _forms(html):
    parser = RunnerForms()
    parser.feed(html)
    return parser.forms


def _assert_form_contract(forms):
    assert forms
    for form in forms:
        attrs = form["attrs"]
        assert attrs.get("method") == "post"
        assert attrs["action"].startswith("/learn/sessions/")
        assert "data-runner-form" in attrs
        assert attrs["data-api"].startswith("/api/v1/sessions/")
        assert any(field.get("name") == "csrfmiddlewaretoken" for field in form["inputs"])

        action = urlsplit(attrs["action"]).path.rstrip("/").split("/")
        api = urlsplit(attrs["data-api"]).path.rstrip("/").split("/")
        name = action[-2] if action[-1].isdigit() else action[-1]
        expected = {"submit": "attempts"}.get(name, name)
        actual = api[-2] if api[-1].isdigit() else api[-1]
        assert actual == expected
        if name == "submit":
            assert attrs.get("data-answer-type") in {"option", "tokens", "text"}
        else:
            assert "data-answer-type" not in attrs


@pytest.mark.django_db
def test_every_lesson_runner_state_has_api_hooks_and_post_fallback(client, user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)
    seen_types = set()

    while True:
        session.refresh_from_db()
        current = session.current_activity
        _assert_form_contract(_forms(_runner_html(client, session.id)))
        if current is None or current.kind == "summary":
            break
        if current.kind in {"exercise", "assessment_item"}:
            _assert_form_contract(_forms(_runner_html(client, session.id)))
            presentation = services.present_activity(user=user, session_id=session.id, order=current.order)
            snapshot = services.get_snapshot(user=user, session_id=session.id)
            seen_types.add(snapshot["current"]["exercise"]["rendered"]["type"])
            _assert_form_contract(_forms(_runner_html(client, session.id)))
            services.submit_attempt(
                user=user,
                session_id=session.id,
                order=current.order,
                presentation_id=str(presentation.id),
                idempotency_key=uuid.uuid4().hex,
                answer=_answer_for(session, current.order, presentation),
            )
            _assert_form_contract(_forms(_runner_html(client, session.id)))
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})

    assert seen_types == {"options", "tokens", "text"}
    summary = services.finish(user=user, session_id=session.id)
    assert summary["counts"]
    assert _forms(_runner_html(client, session.id)) == []


@pytest.mark.django_db
def test_pause_resume_and_review_runner_forms_have_hooks(client, user, lesson, finished_lesson_session):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)
    client.force_login(user)
    services.pause(user=user, session_id=session.id)
    paused = _forms(_runner_html(client, session.id))
    _assert_form_contract(paused)
    assert any(form["attrs"]["data-api"].endswith("/resume/") for form in paused)
    services.resume(user=user, session_id=session.id)
    active = _forms(_runner_html(client, session.id))
    assert any(form["attrs"]["data-api"].endswith("/pause/") for form in active)
    assert any(form["attrs"]["data-api"].endswith("/cancel/") for form in active)

    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(minutes=1))
    review, _ = services.start_review_session(user=user)
    _assert_form_contract(_forms(_runner_html(client, review.id)))
    current = review.current_activity
    presentation = services.present_activity(user=user, session_id=review.id, order=current.order)
    _assert_form_contract(_forms(_runner_html(client, review.id)))
    services.submit_attempt(
        user=user,
        session_id=review.id,
        order=current.order,
        presentation_id=str(presentation.id),
        idempotency_key=uuid.uuid4().hex,
        answer=_review_answer(current),
    )
    _assert_form_contract(_forms(_runner_html(client, review.id)))


def test_runner_ajax_script_contract():
    source = (Path(__file__).resolve().parents[1] / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "data-runner-form" in source
    assert "data-answer-type" in source
    assert "outerHTML" in source
    assert 'application/json' in source
    assert "X-CSRFToken" in source
    assert "data-runner-sending" in source


def test_runner_submit_builds_payloads_replaces_root_and_recovers():
    script = r"""
      const fs = require("fs");
      const assert = require("assert");
      const listeners = {};
      class Element {
        constructor(attrs) { this.attrs = attrs || {}; this.buttons = []; this.fields = {}; this.children = []; }
        getAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attrs, name) ? this.attrs[name] : null; }
        setAttribute(name, value) { this.attrs[name] = String(value); }
        removeAttribute(name) { delete this.attrs[name]; }
        hasAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attrs, name); }
        querySelector(selector) { return this.fields[selector] || null; }
        querySelectorAll(selector) { return selector === "input[type='radio']" ? [] : this.buttons; }
        closest() { return null; }
        getElementById(id) { return id === "session-feedback" ? this.feedback : null; }
        focus() { document.activeElement = this; }
      }
      const documentElement = new Element();
      const csrf = { value: "csrf-token" };
      let currentRoot = null;
      let replaced = "";
      const document = {
        documentElement,
        activeElement: null,
        cookie: "",
        addEventListener(type, handler) { (listeners[type] ||= []).push(handler); },
        getElementById(id) {
          if (id === "runner-root") return currentRoot;
          if (id === "session-feedback") return currentRoot ? currentRoot.feedback : null;
          if (id === "main") return new Element();
          return null;
        },
        querySelector(selector) { return selector === "input[name='csrfmiddlewaretoken']" ? csrf : null; },
        querySelectorAll() { return []; },
        contains(node) { return node === currentRoot; },
      };
      const window = {
        location: { origin: "http://localhost", href: "http://localhost/" },
        addEventListener() {}, matchMedia() { return { matches: false }; },
        setTimeout() { return 1; }, clearTimeout() {}, scrollTo() {}, history: { pushState() {} },
      };
      global.document = document;
      global.window = window;
      eval(fs.readFileSync(process.argv[1], "utf8"));
      const messages = [];
      const redirects = [];
      window.deutschApp.toast = function (text, level) { messages.push([text, level]); };
      window.deutschApp.navigateTo = function (url) { redirects.push(url); return Promise.resolve(); };
      window.deutschApp.initAll(document);
      const submitListeners = listeners.submit || [];
      const runnerSubmit = submitListeners.find(function (handler) { return handler.name === "submitRunnerForm"; });
      assert.strictEqual(typeof runnerSubmit, "function", "runner submit handler missing");
      function eventFor(form) {
        return { target: form, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
      }
      function makeForm(type, fields, api) {
        const form = new Element({ "data-runner-form": "", "data-api": api || "/api/v1/sessions/s/attempts/2/" });
        if (type) form.setAttribute("data-answer-type", type);
        form.fields = fields;
        form.buttons = [new Element(), new Element()];
        form.buttons[0].disabled = false;
        form.buttons[1].disabled = true;
        return form;
      }
      (async function () {
        const requests = [];
        global.fetch = function (url, options) {
          requests.push({ url, options, payload: JSON.parse(options.body) });
          return Promise.resolve({ ok: true, json: () => Promise.resolve({ ok: true, ui: {}, message_fa: null, redirect: null }) });
        };
        const cases = [
          ["option", { "input[name='option_id']:checked": { value: "option-1" }, "input[name='used_hint']": { value: "1" } }, { type: "option", option_id: "option-1" }, true],
          ["tokens", { "input[name='token_order']": { value: "token-c,token-a,,token-b" } }, { type: "tokens", order: ["token-c", "token-a", "token-b"] }, false],
          ["text", { "input[name='answer']": { value: "der Name" }, "input[name='reveal']": { value: "1" } }, { type: "text", value: "der Name" }, false],
        ];
        for (const item of cases) {
          const fields = Object.assign({
            "input[name='presentation_id']": { value: "presentation-1" },
            "input[name='idempotency_key']": { value: "key-1" },
          }, item[1]);
          const form = makeForm(item[0], fields);
          const event = eventFor(form);
          await runnerSubmit(event);
          assert.strictEqual(event.defaultPrevented, true);
          const request = requests[requests.length - 1];
          assert.strictEqual(request.url, "/api/v1/sessions/s/attempts/2/");
          assert.strictEqual(request.options.method, "POST");
          assert.strictEqual(request.options.credentials, "same-origin");
          assert.strictEqual(request.options.headers["Content-Type"], "application/json");
          assert.strictEqual(request.options.headers["X-CSRFToken"], "csrf-token");
          assert.deepStrictEqual(request.payload, {
            presentation_id: "presentation-1", idempotency_key: "key-1", answer: item[2],
            used_hint: item[3], revealed: item[0] === "text", used_transcript: false, smooth: true,
          });
          assert.strictEqual(form.getAttribute("aria-busy"), null);
          assert.strictEqual(form.buttons[0].disabled, false);
          assert.strictEqual(form.buttons[1].disabled, true);
        }

        let resolveFetch;
        global.fetch = function () { return new Promise(function (resolve) { resolveFetch = resolve; }); };
        const inFlight = makeForm(null, {}, "/api/v1/sessions/s/observe/0/");
        inFlight.setAttribute("data-initial", "1");
        const first = runnerSubmit(eventFor(inFlight));
        runnerSubmit(eventFor(inFlight));
        assert.strictEqual(inFlight.getAttribute("aria-busy"), "true");
        assert.strictEqual(inFlight.buttons[0].disabled, true);

        const oldRoot = new Element({ id: "runner-root" });
        Object.defineProperty(oldRoot, "innerHTML", { set() { throw new Error("nested root assignment"); } });
        Object.defineProperty(oldRoot, "outerHTML", { set(value) { replaced = value; currentRoot = newRoot; } });
        const answerInput = new Element();
        const feedback = new Element();
        const newRoot = new Element({ id: "runner-root", tabindex: "-1" });
        newRoot.feedback = feedback;
        newRoot.fields["[autofocus]"] = answerInput;
        currentRoot = oldRoot;
        resolveFetch({ ok: true, json: () => Promise.resolve({
          ok: true, message_fa: null, redirect: null,
          ui: { html: '<div id="runner-root" tabindex="-1"></div>' },
        }) });
        await first;
        assert.strictEqual(replaced, '<div id="runner-root" tabindex="-1"></div>');
        assert.strictEqual(document.activeElement, feedback);

        currentRoot = newRoot;
        global.fetch = function () { return Promise.resolve({ ok: true, json: () => Promise.resolve({
          ok: true, message_fa: null, redirect: "/today/", ui: {},
        }) }); };
        await runnerSubmit(eventFor(makeForm(null, {}, "/api/v1/sessions/s/cancel/")));
        assert.deepStrictEqual(redirects, ["/today/"]);

        currentRoot = newRoot;
        global.fetch = function () { return Promise.resolve({ ok: false, json: () => Promise.resolve({
          ok: false, error: { message_fa: "پاسخ نامعتبر است." },
        }) }); };
        const failed = makeForm(null, {}, "/api/v1/sessions/s/advance/");
        failed.setAttribute("aria-busy", "true");
        await runnerSubmit(eventFor(failed));
        assert.strictEqual(failed.getAttribute("aria-busy"), null);
        assert.strictEqual(failed.buttons[0].disabled, false);
        assert.strictEqual(failed.buttons[1].disabled, true);
        assert.deepStrictEqual(messages[messages.length - 1], ["پاسخ نامعتبر است.", "error"]);

        let calls = 0;
        global.fetch = function () { calls += 1; return new Promise(function () {}); };
        const ordinary = makeForm(null, {});
        ordinary.removeAttribute("data-runner-form");
        runnerSubmit(eventFor(ordinary));
        const noApi = makeForm(null, {});
        noApi.removeAttribute("data-api");
        runnerSubmit(eventFor(noApi));
        assert.strictEqual(calls, 0);
        assert.strictEqual(ordinary.getAttribute("data-runner-sending"), null);
        console.log("ok");
      })().catch(function (error) { console.error(error); process.exit(1); });
    """
    assert shutil.which("node"), "Node.js is required to check runner behavior"
    result = subprocess.run(
        ["node", "-e", script, str(Path(__file__).resolve().parents[1] / "static" / "js" / "app.js")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
