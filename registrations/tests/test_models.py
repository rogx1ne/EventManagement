from __future__ import annotations

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from events.models import Event
from registrations.models import Registration


@pytest.mark.django_db
def test_registration_rejects_inactive_event() -> None:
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
        max_capacity=1,
        organizer=organizer,
        is_active=False,
    )
    reg = Registration(event=event, participant=participant)
    with pytest.raises(ValidationError):
        reg.full_clean()


@pytest.mark.django_db
def test_registration_rejects_over_capacity() -> None:
    User = get_user_model()
    organizer = User.objects.create_user(username="org2", password="pass12345", role=User.Role.ORGANIZER)
    participant1 = User.objects.create_user(username="p1", password="pass12345", role=User.Role.PARTICIPANT)
    participant2 = User.objects.create_user(username="p2", password="pass12345", role=User.Role.PARTICIPANT)
    start = timezone.now() + timedelta(days=1)
    event = Event.objects.create(
        title="T",
        description="D",
        location="L",
        start_datetime=start,
        end_datetime=start + timedelta(hours=1),
        event_type=Event.EventType.FREE,
        ticket_price=None,
        max_capacity=1,
        organizer=organizer,
        is_active=True,
    )
    Registration.objects.create(event=event, participant=participant1, payment_status=Registration.PaymentStatus.PAID)
    reg2 = Registration(event=event, participant=participant2, payment_status=Registration.PaymentStatus.PAID)
    with pytest.raises(ValidationError):
        reg2.full_clean()
