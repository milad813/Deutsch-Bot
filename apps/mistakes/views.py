"""Mistakes notebook pages (spec 13 page contract)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial

from . import services
from .selectors import mistakes_data


@login_required
def list_errors(request):
    data = mistakes_data(request.user, request.GET.get("status"))
    context = {
        "active": data["active"],
        "resolved": data["resolved"],
        "counts": data["counts"],
        "status": data["status"],
    }
    if wants_partial(request):
        return partial_json(
            request, template="mistakes/_list_body.html", context=context,
            title="دفترچهٔ اشتباهات", nav_key="mistakes",
        )
    return render(request, "mistakes/list.html", context)


@login_required
@require_POST
def practice(request):
    """Start (or resume) a remediation session over due mistakes."""
    session, _ = services.start_remediation_session(request.user, error_id=request.POST.get("error_id") or None)
    if session is None:
        messages.info(request, "فعلاً خطایی برای تمرین آماده نیست.")
        return redirect("mistakes:list")
    return redirect("learning:runner", session_id=session.id)


@login_required
@require_POST
def archive(request, error_id):
    error = services.archive(request.user, error_id)
    if error is None:
        messages.error(request, "این خطا پیدا نشد.")
    else:
        messages.info(request, "خطا بایگانی شد؛ بایگانی با حل‌شدن فرق دارد و موفقیت حساب نمی‌شود.")
    return redirect("mistakes:list")


@login_required
@require_POST
def ignore(request, error_id):
    error = services.archive(request.user, error_id, ignored=True)
    if error is None:
        messages.error(request, "این خطا پیدا نشد.")
    else:
        messages.info(request, "این خطا نادیده گرفته شد.")
    return redirect("mistakes:list")


@login_required
@require_POST
def report_label(request, error_id):
    error = services.report_label(request.user, error_id, note=request.POST.get("note", ""))
    if error is None:
        messages.error(request, "این خطا پیدا نشد.")
    else:
        messages.info(request, "گزارش ثبت شد؛ برچسب خطا بازبینی می‌شود.")
    return redirect("mistakes:list")
