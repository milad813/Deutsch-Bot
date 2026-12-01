"""Speaking practice views: consent-gated upload, typed fallback, delete."""
import hashlib
from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import ConsentRecord
from apps.content.models import MediaAsset
from apps.curriculum.models import ContentStatus

from .models import SpeakingAttempt, SpeakingTask

MAX_AUDIO_BYTES = 10 * 1024 * 1024
MAX_DURATION_MS = 90_000
AUDIO_CONTENT_TYPES = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".oga": "audio/ogg",
    ".m4a": "audio/mp4",
    ".mp4": "audio/mp4",
    ".wav": "audio/wav",
}


def _task(slug):
    return get_object_or_404(SpeakingTask, slug=slug, status=ContentStatus.PUBLISHED)


def _page_context(request, task):
    return {
        "task": task,
        "attempts": SpeakingAttempt.objects.filter(user=request.user, task=task)
        .select_related("asset")
        .order_by("-created_at"),
        "consent_given": ConsentRecord.objects.filter(
            user=request.user, kind=ConsentRecord.KIND_AUDIO_UPLOAD, granted=True, revoked_at__isnull=True
        ).exists(),
    }


@login_required
def task_view(request, slug):
    task = _task(slug)
    return render(request, "speaking/task.html", _page_context(request, task))


def _rating(post):
    try:
        value = int(post.get("self_rating", ""))
    except (TypeError, ValueError):
        return None
    return value if 1 <= value <= 5 else None


def _checklist(post, task):
    return {item: True for index, item in enumerate(task.checklist) if post.get(f"check_{index}")}


@login_required
@require_POST
def submit(request, slug):
    task = _task(slug)
    note = (request.POST.get("note") or "").strip()
    checklist = _checklist(request.POST, task)
    rating = _rating(request.POST)
    audio = request.FILES.get("audio")

    if audio is None:
        if not note:
            return HttpResponseBadRequest("ضبط صدا یا متن پاسخ لازم است.")
        SpeakingAttempt.objects.create(
            user=request.user, task=task, note=note[:5000], self_rating=rating, checklist=checklist
        )
        messages.success(request, "پاسخ متنی ثبت شد. یادت باشد خودت را با نمونهٔ آلمانی مقایسه کنی.")
        return redirect("speaking:task", slug=task.slug)

    already_consented = ConsentRecord.objects.filter(
        user=request.user, kind=ConsentRecord.KIND_AUDIO_UPLOAD, granted=True, revoked_at__isnull=True
    ).exists()
    if not already_consented and request.POST.get("consent") != "1":
        return HttpResponseBadRequest("برای ارسال صدا باید رضایت ذخیرهٔ صدا را بدهی.")
    if audio.size > MAX_AUDIO_BYTES:
        return HttpResponseBadRequest("حجم صدا بیش از ۱۰ مگابایت است.")
    suffix = Path(audio.name or "").suffix.lower()
    if suffix not in AUDIO_CONTENT_TYPES:
        return HttpResponseBadRequest("فرمت فایل صدا پشتیبانی نمی‌شود.")
    if not (audio.content_type or "").startswith("audio/"):
        return HttpResponseBadRequest("فایل ارسالی صدا نیست.")
    try:
        duration_ms = int(request.POST.get("duration_ms", "0"))
    except (TypeError, ValueError):
        duration_ms = 0
    if duration_ms <= 0 or duration_ms > MAX_DURATION_MS:
        return HttpResponseBadRequest("مدت ضبط باید بین ۱ ثانیه و ۹۰ ثانیه باشد.")

    if not already_consented:
        ConsentRecord.objects.create(
            user=request.user,
            kind=ConsentRecord.KIND_AUDIO_UPLOAD,
            granted=True,
            source="speaking-upload",
        )

    content = audio.read()
    audio.seek(0)
    asset = MediaAsset(
        kind=MediaAsset.Kind.AUDIO,
        owner=request.user,
        visibility=MediaAsset.Visibility.PRIVATE,
        status=MediaAsset.AssetStatus.READY,
        source=f"speaking:{task.id}",
        license="user-recording",
        size_bytes=audio.size,
        duration_ms=duration_ms,
        checksum_sha256=hashlib.sha256(content).hexdigest(),
    )
    asset.file.save(audio.name, audio, save=False)
    asset.save()
    SpeakingAttempt.objects.create(
        user=request.user, task=task, asset=asset, self_rating=rating, checklist=checklist, note=note[:5000]
    )
    messages.success(request, "ضبط ذخیره شد. حالا خودت گوش بده و با نمونهٔ آلمانی مقایسه کن.")
    return redirect("speaking:task", slug=task.slug)


@login_required
def audio(request, attempt_id):
    """Stream a private recording to its owner only (never a public media URL)."""
    attempt = (
        SpeakingAttempt.objects.filter(pk=attempt_id, user=request.user).select_related("asset").first()
    )
    if attempt is None or attempt.asset is None or not attempt.asset.file:
        raise Http404
    suffix = Path(attempt.asset.file.name.lower()).suffix
    content_type = AUDIO_CONTENT_TYPES.get(suffix)
    if content_type is None:
        raise Http404
    response = FileResponse(attempt.asset.file.open("rb"), content_type=content_type)
    response["Cache-Control"] = "private, no-store"
    response["Content-Disposition"] = 'inline; filename="speaking-recording"'
    response["X-Content-Type-Options"] = "nosniff"
    return response


@login_required
@require_POST
def delete(request, attempt_id):
    attempt = SpeakingAttempt.objects.filter(pk=attempt_id, user=request.user).select_related("asset").first()
    if attempt is None:
        raise Http404
    slug = attempt.task.slug
    asset = attempt.asset
    if asset is not None:
        if asset.file:
            asset.file.delete(save=False)
        asset.delete()
    attempt.delete()
    messages.info(request, "ضبط و ردیف مربوط حذف شد.")
    return redirect("speaking:task", slug=slug)
