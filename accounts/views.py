from __future__ import annotations

from decimal import Decimal
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from events.forms import EventSearchForm
from events.models import Event
from registrations.models import Registration

from .forms import SignUpForm
from .models import User
from .utils import is_admin, is_organizer, is_participant


def register(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user: User = form.save(commit=False)
            user.role = form.cleaned_data["role"]
            user.save()
            login(request, user)
            messages.success(request, "Account created successfully.")
            return redirect("dashboard")
    else:
        form = SignUpForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    if is_admin(request.user):
        q = (request.GET.get("q") or "").strip()
        events_qs = Event.objects.all()
        if q:
            events_qs = events_qs.filter(Q(title__icontains=q) | Q(location__icontains=q))

        events_qs = events_qs.annotate(
            participant_count=Count("registrations", filter=Q(registrations__is_cancelled=False))
        )
        paginator = Paginator(events_qs.order_by("-start_datetime"), 10)
        events_page = paginator.get_page(request.GET.get("page"))

        total_registrations = Registration.objects.filter(is_cancelled=False).count()
        total_revenue = Decimal("0.00")
        for event in Event.objects.all():
            total_revenue += event.total_revenue()
        return render(
            request,
            "accounts/dashboard_admin.html",
            {
                "events": events_page,
                "q": q,
                "pagination_query": urlencode({"q": q}) if q else "",
                "total_registrations": total_registrations,
                "total_revenue": total_revenue,
            },
        )

    if is_organizer(request.user):
        q = (request.GET.get("q") or "").strip()
        events_qs = Event.objects.filter(organizer=request.user)
        if q:
            events_qs = events_qs.filter(Q(title__icontains=q) | Q(location__icontains=q))

        events_qs = events_qs.annotate(
            participant_count=Count("registrations", filter=Q(registrations__is_cancelled=False))
        )
        paginator = Paginator(events_qs.order_by("-start_datetime"), 10)
        events_page = paginator.get_page(request.GET.get("page"))

        return render(
            request,
            "accounts/dashboard_organizer.html",
            {"events": events_page, "q": q, "pagination_query": urlencode({"q": q}) if q else ""},
        )

    if is_participant(request.user):
        events_qs = Event.objects.filter(is_active=True, start_datetime__gte=timezone.now()).order_by("start_datetime")
        form = EventSearchForm(request.GET or None)
        pagination_params: dict[str, str] = {}
        if form.is_valid():
            q = form.cleaned_data.get("q")
            if q:
                events_qs = events_qs.filter(title__icontains=q)
                pagination_params["q"] = q
            location = form.cleaned_data.get("location")
            if location:
                events_qs = events_qs.filter(location__icontains=location)
                pagination_params["location"] = location
            event_type = form.cleaned_data.get("event_type")
            if event_type:
                events_qs = events_qs.filter(event_type=event_type)
                pagination_params["event_type"] = event_type
            date_from = form.cleaned_data.get("date_from")
            if date_from:
                events_qs = events_qs.filter(start_datetime__date__gte=date_from)
                pagination_params["date_from"] = date_from.isoformat()
            date_to = form.cleaned_data.get("date_to")
            if date_to:
                events_qs = events_qs.filter(start_datetime__date__lte=date_to)
                pagination_params["date_to"] = date_to.isoformat()

        paginator = Paginator(events_qs, 10)
        events_page = paginator.get_page(request.GET.get("page"))

        my_regs_qs = (
            Registration.objects.filter(participant=request.user, is_cancelled=False)
            .select_related("event")
            .order_by("-registered_at")
        )
        my_regs = my_regs_qs[:25]
        my_regs_total = my_regs_qs.count()
        my_event_ids = set(my_regs_qs.values_list("event_id", flat=True))

        return render(
            request,
            "accounts/dashboard_participant.html",
            {
                "events": events_page,
                "form": form,
                "pagination_query": urlencode(pagination_params),
                "my_regs": my_regs,
                "my_regs_total": my_regs_total,
                "my_event_ids": my_event_ids,
            },
        )

    messages.error(request, "Your account does not have a valid role assigned. Contact the administrator.")
    return redirect("logout")
