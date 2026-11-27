from django.http import JsonResponse
from django.template.loader import render_to_string


def wants_partial(request) -> bool:
    return request.method == "GET" and request.GET.get("partial") == "1"


def partial_json(request, *, template, context, title, nav_key):
    html = render_to_string(template, context, request=request)
    return JsonResponse({"ok": True, "data": {"title": title, "nav_key": nav_key, "html": html}})
