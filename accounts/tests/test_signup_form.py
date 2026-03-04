from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model

from accounts.forms import SignUpForm


@pytest.mark.django_db
def test_signup_form_disallows_admin_role() -> None:
    User = get_user_model()
    form = SignUpForm(
        data={
            "username": "x",
            "email": "x@example.com",
            "role": User.Role.ADMIN,
            "password1": "pass12345!!",
            "password2": "pass12345!!",
        }
    )
    assert form.is_valid() is False
    assert "role" in form.errors
