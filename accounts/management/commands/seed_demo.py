from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.utils import OperationalError
from django.utils import timezone

from events.models import Event
from registrations.models import Registration


class Command(BaseCommand):
    help = "Seed demo users, events, and registrations for a quick walkthrough."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing demo objects first (users/events/registrations created by this command).",
        )

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        try:
            reset: bool = bool(options["reset"])
            User = get_user_model()

            demo_password = "demo12345"
            admin_username = "demo_admin"
            organizer_username = "demo_organizer"
            participant_username = "demo_participant"
            participant2_username = "demo_participant2"

            if reset:
                Registration.objects.filter(
                    participant__username__in=[
                        admin_username,
                        organizer_username,
                        participant_username,
                        participant2_username,
                    ]
                ).delete()
                Event.objects.filter(title__startswith="[DEMO]").delete()
                User.objects.filter(
                    username__in=[
                        admin_username,
                        organizer_username,
                        participant_username,
                        participant2_username,
                    ]
                ).delete()
            admin, admin_created = User.objects.get_or_create(
                username=admin_username,
                defaults={
                    "email": "admin@example.com",
                    "role": User.Role.ADMIN,
                    "is_staff": True,
                    "is_superuser": True,
                },
            )
            if admin_created:
                admin.set_password(demo_password)
                admin.save()

            organizer, organizer_created = User.objects.get_or_create(
                username=organizer_username,
                defaults={"email": "organizer@example.com", "role": User.Role.ORGANIZER},
            )
            if organizer_created:
                organizer.set_password(demo_password)
                organizer.save()

            participant, participant_created = User.objects.get_or_create(
                username=participant_username,
                defaults={"email": "participant@example.com", "role": User.Role.PARTICIPANT},
            )
            if participant_created:
                participant.set_password(demo_password)
                participant.save()

            participant2, participant2_created = User.objects.get_or_create(
                username=participant2_username,
                defaults={"email": "participant2@example.com", "role": User.Role.PARTICIPANT},
            )
            if participant2_created:
                participant2.set_password(demo_password)
                participant2.save()

            now = timezone.now()
            demo_events = [
                {
                    "title": "[DEMO] Free Workshop: Django Basics",
                    "description": "An intro workshop for Django fundamentals.",
                    "location": "Auditorium A",
                    "start_datetime": now + timedelta(days=2),
                    "end_datetime": now + timedelta(days=2, hours=2),
                    "event_type": Event.EventType.FREE,
                    "ticket_price": None,
                    "max_capacity": 50,
                    "organizer": organizer,
                    "is_active": True,
                },
                {
                    "title": "[DEMO] Paid Conference: Tech Summit",
                    "description": "A paid conference demonstrating revenue + payment workflows.",
                    "location": "Main Hall",
                    "start_datetime": now + timedelta(days=7),
                    "end_datetime": now + timedelta(days=7, hours=6),
                    "event_type": Event.EventType.PAID,
                    "ticket_price": Decimal("199.00"),
                    "max_capacity": 200,
                    "organizer": organizer,
                    "is_active": True,
                },
                {
                    "title": "[DEMO] Past Event (for admin/organizer view)",
                    "description": "A past event to show that admin/organizer can see historical items.",
                    "location": "Room 101",
                    "start_datetime": now - timedelta(days=3),
                    "end_datetime": now - timedelta(days=3, hours=-1),
                    "event_type": Event.EventType.FREE,
                    "ticket_price": None,
                    "max_capacity": 30,
                    "organizer": organizer,
                    "is_active": False,
                },
            ]

            created_events: list[Event] = []
            for payload in demo_events:
                existing = Event.objects.filter(title=payload["title"]).order_by("id").first()
                if existing:
                    event = existing
                else:
                    event = Event.objects.create(**payload)
                created_events.append(event)

            free_event = next(e for e in created_events if e.title.startswith("[DEMO] Free Workshop"))
            paid_event = next(e for e in created_events if e.title.startswith("[DEMO] Paid Conference"))

            reg_free, _ = Registration.objects.get_or_create(
                event=free_event,
                participant=participant,
                defaults={
                    "payment_status": Registration.PaymentStatus.PAID,
                    "attendance_status": Registration.AttendanceStatus.REGISTERED,
                },
            )

            reg_paid, _ = Registration.objects.get_or_create(
                event=paid_event,
                participant=participant,
                defaults={
                    "payment_status": Registration.PaymentStatus.PENDING,
                    "attendance_status": Registration.AttendanceStatus.REGISTERED,
                },
            )

            reg2_free, _ = Registration.objects.get_or_create(
                event=free_event,
                participant=participant2,
                defaults={
                    "payment_status": Registration.PaymentStatus.PAID,
                    "attendance_status": Registration.AttendanceStatus.ATTENDED,
                },
            )

            reg2_paid, _ = Registration.objects.get_or_create(
                event=paid_event,
                participant=participant2,
                defaults={
                    "payment_status": Registration.PaymentStatus.PAID,
                    "attendance_status": Registration.AttendanceStatus.ATTENDED,
                },
            )

            self.stdout.write(self.style.SUCCESS("Demo seed complete."))
            self.stdout.write("")
            self.stdout.write("Login URL: http://127.0.0.1:8000/accounts/login/")
            self.stdout.write(f"Password for all demo accounts: {demo_password}")
            self.stdout.write(f"- Admin: {admin.username}")
            self.stdout.write(f"- Organizer: {organizer.username}")
            self.stdout.write(f"- Participant: {participant.username}")
            self.stdout.write(f"- Participant 2: {participant2.username}")
            self.stdout.write("")
            self.stdout.write("Demo events created/ensured:")
            for e in created_events:
                self.stdout.write(f"- {e.title}")
            self.stdout.write("")
            self.stdout.write("Demo registrations created/ensured:")
            self.stdout.write(f"- {participant.username} -> {free_event.title} ({reg_free.payment_status})")
            self.stdout.write(f"- {participant.username} -> {paid_event.title} ({reg_paid.payment_status})")
            self.stdout.write(f"- {participant2.username} -> {free_event.title} ({reg2_free.payment_status})")
            self.stdout.write(f"- {participant2.username} -> {paid_event.title} ({reg2_paid.payment_status})")
        except OperationalError as exc:
            raise CommandError(
                "Database tables are missing. Run `python manage.py migrate` first, then re-run `python manage.py seed_demo`."
            ) from exc
