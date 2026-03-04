from __future__ import annotations

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from events.models import Event
from registrations.models import Registration


@pytest.mark.django_db
def test_participant_can_register_for_event(client) -> None:
    User = get_user_model()
    organizer = User.objects.create_user(username="org", password="pass12345", role=User.Role.ORGANIZER)
    participant = User.objects.create_user(username="p", password="pass12345", role=User.Role.PARTICIPANT)
    start = timezone.now() + timedelta(days=1)
    event = Event.objects.create(
        title="T",
        description="D",
        location="L",
        start_datetime=start,
        end_datetime=start + timedelta(hours=1),
        event_type=Event.EventType.FREE,
        ticket_price=None,
        max_capacity=10,
        organizer=organizer,
        is_active=True,
    )

    assert client.login(username="p", password="pass12345") is True
    resp = client.post(reverse("register_for_event", args=[event.id]))
    assert resp.status_code == 302
    assert Registration.objects.filter(event=event, participant=participant, is_cancelled=False).count() == 1
