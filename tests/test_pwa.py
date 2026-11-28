"""PWA installation and the public app shell (R13)."""
import json
import struct

from django.conf import settings
from django.urls import resolve


def test_pwa_assets_exist():
    base = settings.BASE_DIR
    assert (base / "static" / "manifest.webmanifest").exists()
    assert (base / "static" / "js" / "sw.js").exists()
    assert (base / "static" / "offline.html").exists()


def test_base_page_links_the_manifest(client, db):
    html = client.get("/").content.decode()
    assert 'rel="manifest"' in html
    assert "/static/manifest.webmanifest" in html
    assert 'rel="apple-touch-icon"' in html
    assert 'data-service-worker="/sw.js"' in html
    assert 'id="install-dialog"' in html


def test_install_manifest_targets_valid_routes_and_png_icons():
    static = settings.BASE_DIR / "static"
    manifest = json.loads((static / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone"
    assert manifest["scope"] == "/"
    assert resolve(manifest["start_url"]).view_name == "curriculum:today"
    for shortcut in manifest["shortcuts"]:
        resolve(shortcut["url"])
    assert {(icon["sizes"], icon["purpose"]) for icon in manifest["icons"]} >= {
        ("192x192", "any"), ("512x512", "any"), ("512x512", "maskable"),
    }
    for icon in manifest["icons"]:
        assert icon["type"] == "image/png"
        png = (settings.BASE_DIR / icon["src"].lstrip("/")).read_bytes()
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", png[16:24]) == tuple(map(int, icon["sizes"].split("x")))


def test_worker_is_public_at_root_and_revalidates(client):
    response = client.get("/sw.js")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/javascript")
    assert response["Cache-Control"] == "no-cache"
    assert b"self.addEventListener" in b"".join(response.streaming_content)


def test_home_explains_how_it_works(client, db):
    html = client.get("/").content.decode()
    assert "چطور کار می‌کند" in html


def test_base_page_has_an_offline_banner(client, db):
    html = client.get("/").content.decode()
    assert 'id="offline-banner"' in html
    app_js = (settings.BASE_DIR / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "offline-banner" in app_js
    assert "navigator.onLine" in app_js
