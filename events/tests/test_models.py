from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from events.models import Event


@pytest.mark.django_db
def test_event_rejects_end_before_start() -> None:
    User = get_user_model()
    organizer = User.objects.create_user(username="org", password="pass12345", role=User.Role.ORGANIZER)
    start = timezone.now() + timedelta(days=1)
    end = start - timedelta(hours=1)
    event = Event(
        title="T",
        description="D",
        location="L",
        start_datetime=start,
        end_datetime=end,
        event_type=Event.EventType.FREE,
        max_capacity=10,
        organizer=organizer,
    )
    with pytest.raises(ValidationError):
        event.full_clean()


@pytest.mark.django_db
def test_paid_event_requires_ticket_price() -> None:
    User = get_user_model()
    organizer = User.objects.create_user(username="org2", password="pass12345", role=User.Role.ORGANIZER)
    start = timezone.now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    event = Event(
        title="Paid",
        description="D",
        location="L",
        start_datetime=start,
        end_datetime=end,
        event_type=Event.EventType.PAID,
        ticket_price=None,
        max_capacity=10,
        organizer=organizer,
    )
    with pytest.raises(ValidationError):
        event.full_clean()


@pytest.mark.django_db
def test_free_event_rejects_nonzero_ticket_price() -> None:
    User = get_user_model()
    organizer = User.objects.create_user(username="org3", password="pass12345", role=User.Role.ORGANIZER)
    start = timezone.now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    event = Event(
        title="Free",
        description="D",
        location="L",
        start_datetime=start,
        end_datetime=end,
        event_type=Event.EventType.FREE,
        ticket_price=Decimal("10.00"),
        max_capacity=10,
        organizer=organizer,
    )
    with pytest.raises(ValidationError):
        event.full_clean()
