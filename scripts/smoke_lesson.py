"""HTTP smoke test: drive the whole reference lesson through the real UI.

This proves the Phase-A vertical slice works end to end through the actual
views (AC01 path) — not correctness of every answer (that is covered by the
pytest suite). Run with the dev server up:

    python manage.py runserver 127.0.0.1:8010
    .venv/Scripts/python.exe scripts/smoke_lesson.py --username demo --password ...
"""
import argparse
import http.cookiejar
import json
import re
import sys
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8010"


def lesson_start(slug):
    return f"/lessons/{slug}/start/"

TEXT_ANSWER = "Ich wohne in Shiraz."  # flow-only smoke; grading correctness lives in pytest


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def get(self, path):
        response = self.opener.open(BASE + path)
        return response.geturl(), response.read().decode()

    def post(self, path, data):
        csrf = next(c.value for c in self.jar if c.name == "csrftoken")
        payload = dict(data)
        payload["csrfmiddlewaretoken"] = csrf
        request = urllib.request.Request(
            BASE + path,
            data=urllib.parse.urlencode(payload).encode(),
            headers={"Referer": BASE + path},
        )
        response = self.opener.open(request)
        return response.geturl(), response.read().decode()


def find_action(html, kinds):
    for kind in kinds:
        match = re.search(rf'action="/learn/sessions/([0-9a-f-]+)/{kind}/(?:([0-9]+)/)?"', html)
        if match:
            return kind, match.group(1), match.group(2)
    return None, None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--lesson", default="stell-dich-vor")
    args = parser.parse_args()

    client = Client()
    _, login_html = client.get("/accounts/login/")
    assert 'dir="rtl"' in login_html, "login page must be RTL Persian"
    after_url, after_html = client.post("/accounts/login/", {"username": args.username, "password": args.password})
    assert "/today" in after_url or "امروز" in after_html, (
        f"login failed → url={after_url!r} body[:200]={after_html[:200]!r}"
    )
    print("✓ login")

    runner_url, runner_html = client.post(lesson_start(args.lesson), {})
    assert "/learn/sessions/" in runner_url, f"expected runner, got {runner_url}"
    session_id = re.search(r"/learn/sessions/([0-9a-f-]+)/", runner_url).group(1)
    print(f"✓ session started: {session_id}")

    steps = 0
    while steps < 80:
        steps += 1
        _, html = client.get(f"/learn/sessions/{session_id}/")
        if "جمع‌بندی جلسه" in html:
            print("✓ summary rendered")
            break
        kind, _, order = find_action(html, ["submit", "present", "observe", "advance", "finish"])
        assert kind, "no actionable form found on the runner page"

        if kind == "submit":
            # exercise the hint flow once on a learning exercise (AC04 UI path)
            if steps == 20 and f"/hint/{order}/" in html:
                client.post(f"/learn/sessions/{session_id}/hint/{order}/", {})
                print(f"  · requested hint on item {order}")
                continue
            presentation_id = re.search(r'name="presentation_id" value="([^"]+)"', html).group(1)
            answer_type = re.search(r'name="answer_type" value="([^"]+)"', html).group(1)
            data = {"presentation_id": presentation_id, "idempotency_key": re.sub(r"\W", "", str(steps)) + "smoke" + session_id[:8]}
            if answer_type == "option":
                data["answer_type"] = "option"
                data["option_id"] = re.search(r'name="option_id" value="([^"]+)"', html).group(1)
            elif answer_type == "tokens":
                data["answer_type"] = "tokens"
                token_ids = re.findall(r'data-token-id="([^"]+)"', html)
                data["token_order"] = ",".join(token_ids)
            else:
                data["answer_type"] = "text"
                data["answer"] = TEXT_ANSWER
            client.post(f"/learn/sessions/{session_id}/submit/{order}/", data)
            print(f"  · submitted item {order} ({answer_type})")
        elif kind == "present":
            client.post(f"/learn/sessions/{session_id}/present/{order}/", {})
            print(f"  · presented item {order}")
        elif kind == "observe":
            client.post(f"/learn/sessions/{session_id}/observe/{order}/", {"payload": json.dumps({"confirmed_ready": True})})
            print(f"  · observed activity {order}")
        elif kind == "advance":
            client.post(f"/learn/sessions/{session_id}/advance/", {})
            print("  · advanced")
        else:  # finish
            client.post(f"/learn/sessions/{session_id}/finish/", {})
            print("✓ finish posted")
            break
    else:
        sys.exit("FAILED: session did not reach the summary within 80 steps")

    _, final_html = client.get(f"/learn/sessions/{session_id}/")
    assert "جمع‌بندی جلسه" in final_html, "summary block must render after finish"
    assert "درست — مستقل" in final_html, "real result counts must be visible"
    assert "آزمون پایان درس" in final_html, "assessment report must be part of the summary (spec 15)"
    print("✓ summary shows real recorded counts + assessment report")
    print("SMOKE OK")


if __name__ == "__main__":
    main()
