"""Serve the worker at the origin root so it can control installed launches."""

from django.contrib.staticfiles import finders
from django.http import FileResponse, Http404
from django.views.decorators.http import require_safe


@require_safe
def service_worker(request):
    source = finders.find("js/sw.js")
    if not source:
        raise Http404
    return FileResponse(
        open(source, "rb"),
        content_type="text/javascript; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )
