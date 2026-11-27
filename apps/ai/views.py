"""Server-rendered AI pages: connection fallback, drill, and roleplay."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.curriculum.models import Lesson

from . import services
from .exceptions import AIError
from .forms import AIConfigurationForm
from .models import AIConversation


@login_required
def settings_page(request):
    if not request.user.is_admin_role:
        raise PermissionDenied
    config = services.config()
    if request.method == "POST":
        form = AIConfigurationForm(request.POST, config=config)
        if form.is_valid():
            form.save(request.user)
            messages.success(request, "اتصال هوش مصنوعی ذخیره شد.")
            return redirect("settings")
    else:
        form = AIConfigurationForm(config=config)
    return render(
        request,
        "ai/settings.html",
        {"form": form, "config": config},
    )


@login_required
def drill(request):
    items = []
    source_words = []
    error = ""
    if not services.available():
        error = "هوش مصنوعی در تنظیمات فعال نشده است."
    elif request.method == "POST":
        try:
            data = services.make_drill(request.user)
            items = data["items"]
            source_words = data["source_words"]
        except AIError as exc:
            error = exc.message_fa
    return render(
        request,
        "ai/drill.html",
        {"items": items, "source_words": source_words, "error": error, "available": services.available()},
    )


def _conversation(user, lesson):
    return (
        AIConversation.objects.filter(user=user, lesson=lesson)
        .order_by("-created_at")
        .first()
    )


@login_required
def roleplay(request, lesson_slug):
    lesson = Lesson.objects.filter(slug=lesson_slug, status="published").first()
    if lesson is None:
        raise PermissionDenied
    conversation = _conversation(request.user, lesson)
    error = ""
    if request.method == "POST":
        if not services.available():
            error = "هوش مصنوعی در تنظیمات فعال نشده است."
        else:
            try:
                services.start_roleplay(request.user, lesson.slug)
            except AIError as exc:
                error = exc.message_fa
            else:
                return redirect("ai:roleplay", lesson_slug=lesson.slug)
    conversation = _conversation(request.user, lesson)
    messages_list = list(conversation.messages.all()) if conversation else []
    return render(
        request,
        "ai/roleplay.html",
        {
            "lesson": lesson,
            "conversation": conversation,
            "chat_messages": messages_list,
            "error": error,
            "available": services.available(),
            "max_turns": services.MAX_TURNS,
        },
    )


@login_required
@require_POST
def roleplay_reply(request, lesson_slug):
    conversation = AIConversation.objects.filter(pk=request.POST.get("conversation_id"), user=request.user).first()
    if conversation is None:
        messages.error(request, "این مکالمه پیدا نشد.")
        return redirect("ai:roleplay", lesson_slug=lesson_slug)
    try:
        services.reply_roleplay(request.user, conversation.pk, request.POST.get("message", ""))
    except AIError as exc:
        messages.error(request, exc.message_fa)
    return redirect("ai:roleplay", lesson_slug=lesson_slug)


@login_required
@require_POST
def roleplay_finish(request, lesson_slug):
    conversation = AIConversation.objects.filter(pk=request.POST.get("conversation_id"), user=request.user).first()
    if conversation is None:
        messages.error(request, "این مکالمه پیدا نشد.")
        return redirect("ai:roleplay", lesson_slug=lesson_slug)
    try:
        services.finish_roleplay(request.user, conversation.pk)
    except AIError as exc:
        messages.error(request, exc.message_fa)
    return redirect("ai:roleplay", lesson_slug=lesson_slug)
