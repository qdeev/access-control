from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.http import Http404
from .services import requests_for_user, get_request_for_user
from .models import Person, Device, AccessEvent, SupportCategory, SupportRequest
from .forms import ContactForm


@login_required
def index(request):
    events = AccessEvent.objects.select_related(
        "person", "device"
    ) if request.user.is_staff else AccessEvent.objects.none()
    
    raw_text = "  система контроля доступа  "
    return render(request, "main/index.html", {
        "events": events,
        "title": "Журнал событий доступа",
        "subtitle": "Веб-панель администрирования СКУД",
        "current_date": timezone.localdate(),
        "raw_text": raw_text,
        "cleaned_text": raw_text.strip(),
    })


@login_required
def contact(request):
    form = ContactForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                item = SupportRequest.objects.create(owner=request.user, **form.cleaned_data)
        except IntegrityError:
            form.add_error("title", "Обращение с такой темой уже существует.")
        else:
            request.session["last_support_request_id"] = item.pk
            return redirect("contact_success")
    return render(request, "main/contact.html", {"form": form})


@login_required
def contact_success(request):
    pk = request.session.get("last_support_request_id")
    item = get_request_for_user(pk, request.user)
    if item is None:
        return redirect("contact")
    return render(request, "main/contact_success.html", {"data": item})


@login_required
def request_list(request):
    items = requests_for_user(request.user).filter(status="pub")
    return render(request, "main/request_list.html", {"items": items})

@login_required
def my_requests(request):
    items = requests_for_user(request.user)
    return render(request, "main/request_list.html", {"items": items, "personal": True})

@login_required
def request_detail(request, pk):
    item = get_request_for_user(pk, request.user)
    if item is None:
        raise Http404("Обращение не найдено")
    return render(request, "main/request_detail.html", {"item": item})


@login_required
def admin_info(request):
    return render(request, "main/admin_info.html", {
        "people_count": Person.objects.count(),
        "devices_count": Device.objects.count(),
        "events_count": AccessEvent.objects.count(),
        "granted_count": AccessEvent.objects.filter(
            is_granted=True
        ).count(),
        "denied_count": AccessEvent.objects.filter(
            is_granted=False
        ).count(),
    })


@login_required
def person_detail(request, pk):
    if not request.user.is_staff:
        return render(
            request, "main/access_denied.html", status=403
        )

    person = get_object_or_404(Person, pk=pk)
    return render(request, "main/person_detail.html", {
        "person": person,
    })


@login_required
def event_detail(request, pk):
    if not request.user.is_staff:
        return render(
            request, "main/access_denied.html", status=403
        )

    event = get_object_or_404(
        AccessEvent.objects.select_related("person", "device"),
        pk=pk,
    )
    return render(request, "main/event_detail.html", {
        "event": event,
    })
