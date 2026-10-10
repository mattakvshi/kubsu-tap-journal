from django.contrib.auth.decorators import login_required
from django.db import DatabaseError, connection
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .models import Work


@require_GET
def index(request):
    works = Work.objects.none()
    if request.user.is_authenticated:
        works = Work.objects.all() if request.user.is_staff else Work.objects.filter(owner=request.user)
    return render(request, "works/index.html", {"works": works})


@login_required
@require_POST
def submit(request, pk):
    changed = Work.objects.filter(pk=pk, owner=request.user, state=Work.State.DRAFT).update(
        state=Work.State.SUBMITTED,
    )
    if not changed:
        return HttpResponse("Отправить можно только свой черновик.", status=409)
    return redirect("index")


@login_required
@require_POST
def grade(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden("Оценку выставляет проверяющий.")
    score = request.POST.get("score")
    if score not in {"1", "2", "3", "4", "5"}:
        return HttpResponseBadRequest("Оценка должна быть целым числом от 1 до 5.")
    changed = Work.objects.filter(pk=pk, state=Work.State.SUBMITTED).update(
        state=Work.State.GRADED,
        score=int(score),
    )
    if not changed:
        return HttpResponse("Работа должна быть на проверке.", status=409)
    return redirect("index")


@require_GET
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        return HttpResponse("database unavailable\n", status=503, content_type="text/plain")
    return HttpResponse("ok\n", content_type="text/plain")
