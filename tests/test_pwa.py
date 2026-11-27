"""Basic PWA: manifest, service worker and offline shell (R13)."""
from django.conf import settings


def test_pwa_assets_exist():
    base = settings.BASE_DIR
    assert (base / "static" / "manifest.webmanifest").exists()
    assert (base / "static" / "js" / "sw.js").exists()
    assert (base / "static" / "offline.html").exists()


def test_base_page_links_the_manifest(client, db):
    html = client.get("/").content.decode()
    assert 'rel="manifest"' in html
    assert "/static/manifest.webmanifest" in html


def test_home_explains_how_it_works(client, db):
    html = client.get("/").content.decode()
    assert "چطور کار می‌کند" in html


def test_base_page_has_an_offline_banner(client, db):
    html = client.get("/").content.decode()
    assert 'id="offline-banner"' in html
    app_js = (settings.BASE_DIR / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "offline-banner" in app_js
    assert "navigator.onLine" in app_js
