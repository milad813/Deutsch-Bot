from pathlib import Path
import shutil
import subprocess

import pytest
from django.urls import reverse

WEBAPP = Path(__file__).resolve().parents[1]
JS_PATH = WEBAPP / "static" / "js" / "app.js"
CSS_PATH = WEBAPP / "static" / "css" / "app.css"


@pytest.mark.django_db
def test_nav_links_carry_ajax_hooks(client, user):
    client.force_login(user)
    html = client.get(reverse("curriculum:today")).content.decode()
    assert "data-nav" in html
    assert 'data-nav-key="today"' in html
    assert 'id="main" tabindex="-1"' in html
    assert 'id="toast-region"' in html


def test_client_exposes_navigation_contract():
    source = JS_PATH.read_text(encoding="utf-8")
    assert "window.deutschApp" in source
    assert "function navigateTo(" in source
    assert "function initAll(" in source
    assert "function toast(" in source
    assert "function csrfToken(" in source
    assert 'searchParams.set("partial", "1")' in source
    assert "credentials: \"same-origin\"" in source
    assert '"X-Requested-With": "XMLHttpRequest"' in source


def test_navigation_updates_history_focus_and_current_link():
    source = JS_PATH.read_text(encoding="utf-8")
    assert "history.pushState" in source
    assert 'addEventListener("popstate"' in source
    assert 'setAttribute("aria-current", "page")' in source
    assert "removeAttribute(\"aria-current\")" in source
    assert "main.focus" in source
    assert "prefers-reduced-motion" in source
    assert "window.location.assign(url)" in source


def test_navigation_current_state_targets_links_only():
    source = JS_PATH.read_text(encoding="utf-8")
    assert 'document.querySelectorAll("a[data-nav-key]")' in source
    assert 'document.querySelectorAll("[data-nav-key]")' not in source


def test_navigation_leaves_non_page_routes_and_modified_clicks_alone():
    source = JS_PATH.read_text(encoding="utf-8")
    for route in ('"/api/"', '"/admin/"', '"/static/"', '"/accounts/"'):
        assert route in source
    assert 'target === "_blank"' in source
    assert "hasAttribute(\"download\")" in source
    assert "event.metaKey" in source
    assert "event.ctrlKey" in source
    assert "event.shiftKey" in source
    assert "event.altKey" in source


def test_client_script_has_valid_javascript_syntax():
    assert shutil.which("node"), "Node.js is required to check the client script"
    result = subprocess.run(
        ["node", "--check", str(JS_PATH)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_client_initializes_without_runtime_errors():
    script = r"""
      const fs = require("fs");
      const listeners = {};
      const root = {
        attrs: {},
        getAttribute(name) { return this.attrs[name] || null; },
        setAttribute(name, value) { this.attrs[name] = value; },
      };
      global.document = {
        documentElement: root,
        cookie: "",
        getElementById() { return null; },
        querySelector() { return null; },
        querySelectorAll() { return []; },
        addEventListener(type, handler) { (listeners[type] ||= []).push(handler); },
      };
      global.window = {
        location: { origin: "http://localhost", href: "http://localhost/" },
        addEventListener(type, handler) { (listeners[type] ||= []).push(handler); },
        matchMedia() { return { matches: false }; },
        setTimeout() { return 1; },
        clearTimeout() {},
        scrollTo() {},
        history: { pushState() {} },
      };
      global.localStorage = { getItem() { return null; }, setItem() {} };
      eval(fs.readFileSync(process.argv[1], "utf8"));
      listeners.DOMContentLoaded.forEach(function (handler) { handler(); });
      window.deutschApp.initAll(document);
      if (typeof window.deutschApp.navigateTo !== "function") throw new Error("missing navigateTo");
      console.log("ok");
    """
    result = subprocess.run(
        ["node", "-e", script, str(JS_PATH)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_loading_and_toast_styles_exist():
    source = CSS_PATH.read_text(encoding="utf-8")
    assert ".toast-close" in source
    assert ".ajax-progress[hidden]" in source
    assert ".toast-info" in source
    assert ".toast-error" in source
    assert ".toast-success" in source


def test_generic_ajax_forms_preserve_progressive_enhancement_contract():
    source = JS_PATH.read_text(encoding="utf-8")
    assert 'form.hasAttribute("data-ajax-form")' in source
    assert 'form.hasAttribute("data-runner-form")' in source
    assert "new FormData(form)" in source
    assert '"X-CSRFToken": window.deutschApp.csrfToken()' in source
    assert "field_errors" in source
    assert 'setAttribute("aria-busy", "true")' in source
    assert "data-ajax-sending" in source
    assert "AbortController" in source
    assert "window.deutschApp.swapMain" in source
    assert "window.deutschApp.navigateTo" in source
    assert "html: button.innerHTML" in source
    assert "button.innerHTML = states[index].html" in source
    assert "label: button.textContent" not in source
    assert "button.textContent = states[index].label" not in source


def test_password_toggle_is_progressive_and_accessible():
    source = JS_PATH.read_text(encoding="utf-8")
    assert "function initPasswordToggle(root)" in source
    assert 'querySelectorAll("[data-password-toggle]")' in source
    assert 'input.type = "text"' in source
    assert 'input.type = "password"' in source
    assert 'setAttribute("aria-pressed"' in source
    assert "initPasswordToggle(root)" in source


def test_busy_state_keeps_submitter_button_value():
    source = JS_PATH.read_text(encoding="utf-8")
    assert "btn !== event.submitter" in source
    assert "new FormData(form, event.submitter)" not in source


def test_session_audio_autoplay_stop_and_mute_contract():
    source = JS_PATH.read_text(encoding="utf-8")
    assert "function stopSessionAudio(" in source
    assert "speechSynthesis.cancel()" in source
    assert "function initAutoplayAudio(" in source
    assert "data-autoplay-audio" in source
    assert "armAudioFallback" in source
    assert "data-audio-toggle" in source
    assert "deutsch:audio-muted" in source
    assert "window.addEventListener(\"pagehide\", stopSessionAudio)" in source
