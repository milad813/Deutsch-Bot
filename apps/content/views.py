"""Vocabulary bank: authored word lists grouped by textbook chapter."""
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial
from apps.api.responses import ok_response
from apps.curriculum.models import CEFRLevel
from apps.reviews import services as review_services
from apps.reviews.models import ReviewCard, ReviewCardState, ReviewTargetType

from . import exporter, importer, services
from .forms import VocabularyEntryForm
from .models import MediaAsset, VocabularyBook, VocabularyChapter, VocabularyEntry


def _editor_only(request):
    if not request.user.can_edit_content:
        raise PermissionDenied


def _books():
    return list(VocabularyBook.objects.order_by("level", "title"))


def _book(request):
    books = VocabularyBook.objects.order_by("level", "title")
    slug = (request.GET.get("book") or "").strip()
    return books.filter(slug=slug).first() or books.first()


def _manage_data(request, *, chapter_order, query, include_hidden, page_number):
    data = _vocabulary_data(
        request,
        chapter_order=chapter_order,
        query=query,
        include_hidden=include_hidden,
        page_number=page_number,
    )
    data["include_hidden"] = include_hidden
    data["all_chapters"] = data["book"].chapters.order_by("order") if data["book"] else []
    return data


def _vocabulary_data(
    request, *, chapter_order: int | None, query: str, default_first: bool = False,
    page_number: int = 1, include_hidden: bool = False,
) -> dict:
    book = _book(request)
    books = _books()
    if book is None:
        return {
            "book": None,
            "books": books,
            "book_slug": "",
            "chapters": [],
            "all_chapters": [],
            "entries_count": 0,
            "query": query,
            "chapter_order": chapter_order,
            "page_obj": None,
        }

    if default_first and chapter_order is None and not query:
        first = book.chapters.order_by("order").first()
        chapter_order = first.order if first else None

    entries = VocabularyEntry.objects.select_related("chapter", "chapter__book").filter(chapter__book=book)
    if not include_hidden:
        entries = entries.filter(is_active=True)
    if chapter_order:
        entries = entries.filter(chapter__order=chapter_order)
    if query:
        entries = entries.filter(
            Q(german__icontains=query)
            | Q(meaning_fa__icontains=query)
            | Q(meaning_en__icontains=query)
            | Q(example_de__icontains=query)
            | Q(collocation_de__icontains=query)
        )
    entries = entries.order_by("chapter__order", "order")
    total = entries.count()
    paginator = Paginator(entries, getattr(settings, "VOCAB_PAGE_SIZE", 100))
    page_obj = paginator.get_page(page_number)
    page_entries = list(page_obj.object_list)

    chapters = []
    for chapter in book.chapters.all().order_by("order"):
        if chapter_order and chapter.order != chapter_order:
            continue
        chapter_entries = [entry for entry in page_entries if entry.chapter_id == chapter.id]
        if chapter_entries:
            chapters.append({"chapter": chapter, "entries": chapter_entries})

    return {
        "book": book,
        "books": books,
        "book_slug": book.slug,
        "chapters": chapters,
        "all_chapters": book.chapters.order_by("order"),
        "entries_count": total,
        "query": query,
        "chapter_order": chapter_order,
        "page_obj": page_obj,
    }


def _filters(request):
    raw_chapter = request.GET.get("chapter", "")
    explicit_filter = bool(raw_chapter)
    if raw_chapter == "all":
        chapter_order = None
    else:
        try:
            chapter_order = int(raw_chapter)
        except (TypeError, ValueError):
            chapter_order = None
    query = (request.GET.get("q") or "").strip()
    try:
        page_number = int(request.GET.get("page", "1"))
    except (TypeError, ValueError):
        page_number = 1
    return chapter_order, query, explicit_filter, page_number


def _is_json_request(request) -> bool:
    return (
        request.content_type == "application/json"
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    )


def _next_url(request, default_name: str) -> str:
    candidate = request.GET.get("next") or request.POST.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return reverse(default_name)


def _action_response(request, *, changed: int, message: str, next_url: str):
    if _is_json_request(request):
        return ok_response({"changed": changed}, message_fa=message, redirect=next_url)
    messages.success(request, message)
    return redirect(next_url)


def _annotate_known(user, data: dict) -> None:
    entries = [entry for group in data["chapters"] for entry in group["entries"]]
    if not entries:
        return
    sense_ids = [entry.sense_id for entry in entries if entry.sense_id]
    phrase_ids = [entry.phrase_id for entry in entries if entry.phrase_id]
    suspended_senses = set(
        ReviewCard.objects.filter(
            user=user,
            state=ReviewCardState.SUSPENDED,
            target_type=ReviewTargetType.SENSE,
            target_id__in=sense_ids,
        ).values_list("target_id", flat=True)
    )
    suspended_phrases = set(
        ReviewCard.objects.filter(
            user=user,
            state=ReviewCardState.SUSPENDED,
            target_type=ReviewTargetType.PHRASE,
            target_id__in=phrase_ids,
        ).values_list("target_id", flat=True)
    )
    for entry in entries:
        entry.is_known = (
            (entry.sense_id in suspended_senses if entry.sense_id else False)
            or (entry.phrase_id in suspended_phrases if entry.phrase_id else False)
        )


@login_required
def vocabulary(request):
    chapter_order, query, explicit_filter, page_number = _filters(request)
    data = _vocabulary_data(
        request,
        chapter_order=chapter_order,
        query=query,
        default_first=not explicit_filter,
        page_number=page_number,
    )
    data["is_editor"] = request.user.can_edit_content
    _annotate_known(request.user, data)
    if wants_partial(request):
        return partial_json(
            request,
            template="content/_vocabulary_body.html",
            context=data,
            title="واژه‌نامه",
            nav_key="vocabulary",
        )
    return render(request, "content/vocabulary.html", data)


@login_required
def manage_list(request):
    _editor_only(request)
    chapter_order, query, _explicit, page_number = _filters(request)
    include_hidden = request.GET.get("hidden") == "1"
    data = _manage_data(
        request,
        chapter_order=chapter_order,
        query=query,
        include_hidden=include_hidden,
        page_number=page_number,
    )
    data["is_editor"] = True
    if wants_partial(request):
        return partial_json(
            request,
            template="content/_manage_body.html",
            context=data,
            title="مدیریت واژه‌ها",
            nav_key="vocabulary",
        )
    return render(request, "content/manage.html", data)


@login_required
def entry_form(request, entry_id=None):
    _editor_only(request)
    entry = get_object_or_404(VocabularyEntry, pk=entry_id) if entry_id else None
    book = entry.chapter.book if entry is not None else _book(request)
    if book is None:
        messages.error(request, "اول یک فایل واژه‌نامه وارد کن تا فصل‌ها ساخته شوند.")
        return redirect("content:import_csv")
    if request.method == "POST":
        form = VocabularyEntryForm(request.POST, book=book, entry=entry)
        if form.is_valid():
            services.save_entry(
                entry=entry,
                chapter=form.cleaned_data["chapter"],
                german=form.cleaned_data["german"],
                word_type=form.cleaned_data["word_type"],
                meaning_fa=form.cleaned_data["meaning_fa"],
                article=form.cleaned_data["article"],
                plural=form.cleaned_data["plural"],
                verb_forms=form.cleaned_data["verb_forms"],
                meaning_en=form.cleaned_data["meaning_en"],
                example_de=form.cleaned_data["example_de"],
                example_fa=form.cleaned_data["example_fa"],
                collocation_de=form.cleaned_data["collocation_de"],
                collocation_fa=form.cleaned_data["collocation_fa"],
                link_lesson=form.cleaned_data["link_lesson"],
            )
            messages.success(request, "واژه ذخیره شد؛ ردیف‌های درس و مرور همگام شدند.")
            return redirect("content:manage_list")
    else:
        form = VocabularyEntryForm(book=book, entry=entry)
    return render(
        request,
        "content/entry_form.html",
        {"form": form, "entry": entry, "book": book},
    )


@login_required
@require_POST
def hide_entry(request, entry_id):
    _editor_only(request)
    entry = get_object_or_404(VocabularyEntry, pk=entry_id)
    if entry.is_active:
        services.hide_entry(entry)
        messages.success(request, "واژه پنهان شد؛ کارت‌ها و تاریخچه حذف نشدند.")
    else:
        services.restore_entry(entry)
        messages.success(request, "واژه دوباره در واژه‌نامه نمایش داده می‌شود.")
    return redirect("content:manage_list")


@login_required
@require_POST
def entry_known(request, entry_id):
    entry = get_object_or_404(VocabularyEntry, pk=entry_id)
    cards = list(
        review_services.cards_for_vocabulary_entry(request.user, entry).exclude(
            state=ReviewCardState.SUSPENDED
        )
    )
    changed = review_services.suspend_cards(request.user, cards)
    message = (
        "واژه به‌عنوان آموخته علامت خورد و از صف مرور خارج شد."
        if changed
        else "کارت مروری برای این واژه در صف تو نبود."
    )
    return _action_response(
        request,
        changed=changed,
        message=message,
        next_url=_next_url(request, "content:vocabulary"),
    )


@login_required
@require_POST
def entry_reset(request, entry_id):
    entry = get_object_or_404(VocabularyEntry, pk=entry_id)
    cards = list(
        review_services.cards_for_vocabulary_entry(request.user, entry).filter(
            state=ReviewCardState.SUSPENDED
        )
    )
    changed = review_services.reset_cards(request.user, cards)
    message = (
        "واژه به صف مرور برگشت."
        if changed
        else "این واژه در حال حاضر معلق نیست."
    )
    return _action_response(
        request,
        changed=changed,
        message=message,
        next_url=_next_url(request, "content:vocabulary"),
    )


@login_required
def import_csv(request):
    _editor_only(request)
    book = _book(request)
    preview = None
    if request.method == "POST":
        upload = request.FILES.get("csv_file")
        if upload is None:
            preview = {"error": "یک فایل CSV انتخاب کن."}
        else:
            try:
                text = importer.decode_csv(upload.read())
            except ValueError as exc:
                preview = {"error": str(exc)}
            else:
                result = importer.parse_csv(text)
                if result.rows and book is not None:
                    mismatched = sorted(
                        {row.get("level", "") for row in result.rows} - {book.level}
                    )
                    if mismatched:
                        result.errors.append(
                            {
                                "row": 1,
                                "message": (
                                    f"سطح فایل ({', '.join(mismatched)}) با کتاب "
                                    f"«{book.title}» ({book.level}) نمی‌خواند."
                                ),
                            }
                        )
                summary = importer.plan_merge(book, result.rows) if result.rows else {
                    "rows": 0, "new": 0, "updated": 0, "chapters": 0,
                }
                preview = {
                    "filename": upload.name,
                    "summary": summary,
                    "errors": result.errors,
                    "warnings": result.warnings[:50],
                    "can_confirm": result.ok and bool(result.rows),
                }
                if preview["can_confirm"]:
                    request.session["vocab_import"] = {
                        "text": text,
                        "filename": upload.name,
                        "book_slug": book.slug if book else "",
                    }
                else:
                    request.session.pop("vocab_import", None)
    return render(request, "content/import.html", {"book": book, "preview": preview})


@login_required
@require_POST
def import_confirm(request):
    _editor_only(request)
    stored = request.session.pop("vocab_import", None)
    if not stored:
        messages.error(request, "پیش‌نمایشی برای تأیید وجود ندارد؛ فایل را دوباره بارگذاری کن.")
        return redirect("content:import_csv")
    result = importer.parse_csv(stored["text"])
    if not result.ok:
        messages.error(request, "فایل معتبر نیست؛ دوباره پیش‌نمایش بگیر.")
        return redirect("content:import_csv")
    book = VocabularyBook.objects.filter(slug=stored.get("book_slug") or "").first()
    if book is None:
        book = _book(request)
    if book is None:
        levels = {row.get("level", "") for row in result.rows}
        level = levels.pop() if len(levels) == 1 else CEFRLevel.A1
        slug = f"starten-wir-{level.lower()}"
        book = VocabularyBook.objects.create(
            slug=slug,
            title=f"Starten Wir {level} — واژه‌نامهٔ من",
            level=level,
            source=slug,
        )
    if {row.get("level", "") for row in result.rows} - {book.level}:
        messages.error(request, "سطح فایل با کتاب انتخاب‌شده نمی‌خواند.")
        return redirect("content:import_csv")
    summary = importer.apply_merge(book, result.rows)
    messages.success(
        request,
        f"ورود انجام شد: {summary['created']} واژهٔ تازه، {summary['updated']} به‌روزرسانی.",
    )
    return redirect("content:manage_list")


@login_required
def export_csv(request):
    _editor_only(request)
    book = _book(request)
    if book is None:
        messages.error(request, "اول واژه‌نامه را وارد کن.")
        return redirect("content:import_csv")
    chapter_order, query, _explicit, _page = _filters(request)
    entries = VocabularyEntry.objects.select_related("chapter", "chapter__book").filter(
        chapter__book=book, is_active=True
    )
    if chapter_order:
        entries = entries.filter(chapter__order=chapter_order)
    if query:
        entries = entries.filter(
            Q(german__icontains=query)
            | Q(meaning_fa__icontains=query)
            | Q(example_de__icontains=query)
        )
    entries = entries.order_by("chapter__order", "order")
    body = "\ufeff" + exporter.build_csv(entries)
    response = HttpResponse(body, content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = (
        f'attachment; filename="{book.slug}-{date.today().isoformat()}.csv"'
    )
    return response


@login_required
@require_POST
def chapter_review(request, chapter_id):
    chapter = get_object_or_404(
        VocabularyChapter.objects.select_related("book"), pk=chapter_id
    )
    created = review_services.ensure_cards_for_chapter(request.user, chapter, start_now=True)
    if created:
        messages.success(
            request,
            f"{created} کارت مرور برای واژه‌های «{chapter.title_fa}» ساخته شد و در صف مرور قرار گرفت.",
        )
    else:
        messages.info(
            request,
            "کارت تازه‌ای ساخته نشد؛ واژه‌های این درس از قبل در صف مرور تو هستند.",
        )
    url = reverse("content:vocabulary")
    return redirect(f"{url}?{urlencode({'book': chapter.book.slug, 'chapter': chapter.order})}")



@login_required
def serve_media(request, path):
    """Private media serving (login required, traversal-safe, Range-capable)."""
    root = Path(settings.MEDIA_ROOT).resolve()
    target = (root / path).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        raise Http404 from None
    if not target.is_file():
        raise Http404

    asset = MediaAsset.objects.filter(file=path).first()
    if asset is None:
        raise Http404
    if asset.owner_id and asset.owner_id != request.user.id:
        raise Http404

    import mimetypes

    guessed_type, _ = mimetypes.guess_type(str(target))
    content_type = guessed_type or "application/octet-stream"
    size = target.stat().st_size
    range_header = (request.headers.get("Range") or "").strip()
    if range_header.startswith("bytes="):
        spec = range_header[6:].split(",", 1)[0].strip()
        try:
            start_text, end_text = spec.split("-", 1)
            if start_text:
                start = int(start_text)
                end = int(end_text) if end_text else size - 1
            else:
                suffix = int(end_text)
                start = max(size - suffix, 0)
                end = size - 1
        except (ValueError, AttributeError):
            start = -1
            end = -1
        if size <= 0 or start < 0 or start >= size or end < start:
            response = HttpResponse(status=416)
            response["Content-Range"] = f"bytes */{size}"
            return response
        end = min(end, size - 1)
        length = end - start + 1
        with open(target, "rb") as handle:
            handle.seek(start)
            data = handle.read(length)
        response = HttpResponse(data, status=206, content_type=content_type)
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
        response["Content-Length"] = str(length)
        response["Accept-Ranges"] = "bytes"
        response["Cache-Control"] = "private, max-age=3600"
        response["X-Content-Type-Options"] = "nosniff"
        return response

    response = FileResponse(open(target, "rb"), content_type=content_type)
    response["Accept-Ranges"] = "bytes"
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@login_required
def transcripts(request):
    """Owner/editor workflow: listen to a track and attach a reviewed transcript."""
    _editor_only(request)
    if request.method == "POST":
        ref = (request.POST.get("source_ref") or "").strip()
        text = (request.POST.get("transcript_de") or "").strip()
        page = request.POST.get("page") or "1"
        asset = MediaAsset.objects.filter(
            source_ref=ref, kind=MediaAsset.Kind.AUDIO
        ).first()
        if asset is None:
            messages.error(request, "این ترک پیدا نشد.")
        elif not text:
            messages.error(request, "رونوشت خالی را ذخیره نمی‌کنم.")
        elif len(text) > 8000:
            messages.error(request, "رونوشت بیش از ۸۰۰۰ نویسه است.")
        else:
            asset.transcript_de = text
            asset.transcript_source = "manual"
            asset.save(update_fields=["transcript_de", "transcript_source"])
            messages.success(request, "رونوشت ذخیره شد.")
        return redirect(f"{reverse('transcripts')}?page={page}")

    pending = MediaAsset.objects.filter(
        kind=MediaAsset.Kind.AUDIO, transcript_de=""
    ).order_by("source_ref")
    reviewed = MediaAsset.objects.filter(kind=MediaAsset.Kind.AUDIO).exclude(
        transcript_de=""
    ).count()
    page_obj = Paginator(pending, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "content/transcripts.html",
        {"page_obj": page_obj, "pending_count": pending.count(), "reviewed_count": reviewed},
    )
