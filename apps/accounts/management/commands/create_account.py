"""Create an account from the documented administrative path.

Registration is invite-only (spec 3.2): there is no public signup view.
Usage:
    python manage.py create_account --username NAME --display-name "..."
        [--role learner|content_editor|content_reviewer|admin] [--staff]
The command prompts for a password interactively (never on the command line).
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "ساخت حساب از مسیر مدیریتی (بدون ثبت‌نام عمومی)"

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--display-name", default="")
        parser.add_argument(
            "--role",
            default="learner",
            choices=["learner", "content_editor", "content_reviewer", "admin"],
        )
        parser.add_argument("--staff", action="store_true", help="دسترسی به Django Admin")
        parser.add_argument("--timezone", default=None)
        parser.add_argument("--email", default="", help="نشانی ایمیل برای بازیابی گذرواژه")

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"].strip()
        if User.objects.filter(username=username).exists():
            raise CommandError(f"حساب «{username}» از قبل وجود دارد.")
        import getpass

        password = getpass.getpass("گذرواژه (حداقل ۱۰ نویسه): ")
        password2 = getpass.getpass("تکرار گذرواژه: ")
        if password != password2:
            raise CommandError("گذرواژه‌ها یکسان نیستند.")
        user = User(
            username=username,
            display_name=options["display_name"],
            role=options["role"],
            email=options["email"],
            is_staff=options["staff"] or options["role"] == "admin",
            is_superuser=options["role"] == "admin",
        )
        if options["timezone"]:
            user.timezone = options["timezone"]
        try:
            validate_password(password, user)
        except ValidationError as exc:
            raise CommandError("گذرواژه ضعیف است: " + " ".join(exc.messages)) from exc
        user.set_password(password)
        user.full_clean(exclude=["password"])
        user.save()
        self.stdout.write(self.style.SUCCESS(f"حساب «{username}» با نقش {options['role']} ساخته شد."))
