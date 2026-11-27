"""Smoke the Starten-Wir night path over HTTP (no AI, no answer keys shipped).

Run from the repo root after seeding Lektion 1:
    PYTHONUTF8=1 .venv/Scripts/python.exe scripts/smoke_tutor_night.py
"""
import os
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

import django  # noqa: E402

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.test import Client  # noqa: E402

from apps.curriculum.models import Lesson  # noqa: E402

LESSON_SLUG = "sw-a1-l01"


def main() -> int:
    User = get_user_model()
    username = f"smoke_{uuid.uuid4().hex[:8]}"
    user = User.objects.create_user(username=username, password=uuid.uuid4().hex)
    client = Client(SERVER_NAME="localhost")
    client.force_login(user)
    try:
        lesson = Lesson.objects.get(slug=LESSON_SLUG)
        response = client.post(f"/learn/starten/{LESSON_SLUG}/night/1/")
        assert response.status_code == 302, response.status_code
        session_id = response.url.rstrip("/").split("/")[-1]
        print(f"started session {session_id}")

        body = client.get(f"/learn/sessions/{session_id}/").content.decode("utf-8")
        assert "هدف‌های این جلسه" in body, "objectives card missing"
        print("objectives card ok")

        for order in (0, 1):
            client.post(f"/learn/sessions/{session_id}/observe/{order}/")
        body = client.get(f"/learn/sessions/{session_id}/").content.decode("utf-8")
        assert "در کلاس آلمانی" in body, "input card missing"
        assert ".mp3" in body, "book audio missing"
        print("teach + input + audio ok")

        client.post(f"/learn/sessions/{session_id}/observe/2/")
        body = client.get(f"/learn/sessions/{session_id}/").content.decode("utf-8")
        assert "انتخاب فرم مناسب" in body, "first drill missing"
        print("first drill renders ok")

        pause = client.post(f"/learn/sessions/{session_id}/pause/")
        assert pause.status_code == 302, pause.status_code
        resume = client.post(f"/learn/sessions/{session_id}/resume/")
        assert resume.status_code == 302, resume.status_code
        print("pause/resume ok")

        finish = client.post(f"/learn/sessions/{session_id}/finish/", {"force": "1"})
        assert finish.status_code == 302, finish.status_code
        body = client.get(f"/learn/sessions/{session_id}/").content.decode("utf-8")
        assert "به انتهای جلسه رسیدی" in body or "جمع‌بندی" in body, "summary missing"
        print("finish/summary ok")
        print("SMOKE OK")
        return 0
    finally:
        user.delete()


if __name__ == "__main__":
    sys.exit(main())
