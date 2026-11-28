"""Resolve playable course assets and serve authenticated media files."""
import mimetypes
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.views.decorators.http import require_safe

from .models import MediaAsset


def study_assets(user_id, refs, *, kind=None):
    """Return ready assets in one query, preferring shared course media."""
    if not refs:
        return {}
    assets = MediaAsset.objects.filter(
        Q(owner__isnull=True) | Q(owner_id=user_id),
        source_ref__in=refs,
        status=MediaAsset.AssetStatus.READY,
    ).exclude(file="").order_by(F("owner_id").asc(nulls_first=True), "pk")
    if kind is not None:
        assets = assets.filter(kind=kind)
    by_ref = {}
    for asset in assets:
        by_ref.setdefault(asset.source_ref, asset)
    return by_ref


def _byte_range(spec, size):
    match = re.fullmatch(r"([0-9]*)-([0-9]*)", spec)
    if not match or not size:
        return None
    first, last = match.groups()
    try:
        if first:
            start, end = int(first), int(last) if last else size - 1
        else:
            start, end = max(size - int(last), 0), size - 1
    except ValueError:
        return None
    if not 0 <= start <= end or start >= size:
        return None
    return start, min(end, size - 1)


def _range_chunks(path, start, length):
    with path.open("rb") as handle:
        handle.seek(start)
        while length:
            chunk = handle.read(min(length, 64 * 1024))
            if not chunk:
                break
            yield chunk
            length -= len(chunk)


@login_required
@require_safe
def serve_media(request, path):
    root = Path(settings.MEDIA_ROOT).resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise Http404
    asset = MediaAsset.objects.filter(file=path).first()
    if asset is None or (asset.owner_id and asset.owner_id != request.user.id):
        raise Http404

    content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
    size = target.stat().st_size
    range_header = request.headers.get("Range", "")
    # The server supports one range. Ignore a multi-range header and serve
    # the whole representation so a client can still play or seek.
    if request.method == "GET" and range_header.startswith("bytes=") and "," not in range_header:
        bounds = _byte_range(range_header[6:].strip(), size)
        if bounds is None:
            return HttpResponse(status=416, headers={"Content-Range": f"bytes */{size}"})
        start, end = bounds
        length = end - start + 1
        response = StreamingHttpResponse(_range_chunks(target, start, length), status=206, content_type=content_type)
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
        response["Content-Length"] = str(length)
    elif request.method == "HEAD":
        response = HttpResponse(content_type=content_type, headers={"Content-Length": str(size)})
    else:
        response = FileResponse(target.open("rb"), content_type=content_type)
    response["Accept-Ranges"] = "bytes"
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Content-Type-Options"] = "nosniff"
    return response
