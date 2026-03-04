from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model


@pytest.mark.django_db
def test_superuser_forces_admin_role() -> None:
    User = get_user_model()
    user = User.objects.create_superuser(username="root", email="root@example.com", password="pass12345")
    user.refresh_from_db()
    assert user.role == User.Role.ADMIN
    assert user.is_staff is True


@pytest.mark.django_db
def test_admin_role_sets_is_staff() -> None:
    User = get_user_model()
    user = User.objects.create_user(username="admin1", password="pass12345", role=User.Role.ADMIN)
    user.refresh_from_db()
    assert user.is_staff is True
