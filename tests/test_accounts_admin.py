"""Administrative account creation must enforce the password policy."""
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_create_account_rejects_weak_password():
    with patch("getpass.getpass", side_effect=["123", "123"]):
        with pytest.raises(CommandError):
            call_command("create_account", username="weak-user", display_name="Weak")
    assert not User.objects.filter(username="weak-user").exists()


def test_create_account_accepts_a_strong_password():
    with patch("getpass.getpass", side_effect=["Str0ng-Pass-2026!", "Str0ng-Pass-2026!"]):
        call_command("create_account", username="strong-user", display_name="Strong")
    assert User.objects.filter(username="strong-user").exists()
