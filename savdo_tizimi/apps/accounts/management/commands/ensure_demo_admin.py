from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from decouple import config


class Command(BaseCommand):
    help = "Demo uchun admin va oddiy foydalanuvchilarni yaratadi yoki yangilaydi."

    def handle(self, *args, **options):
        user_model = get_user_model()

        self.ensure_user(
            user_model=user_model,
            label="Demo admin",
            username=config("DEMO_ADMIN_USERNAME", default="admin").strip(),
            password=config("DEMO_ADMIN_PASSWORD", default="admin123").strip(),
            email=config("DEMO_ADMIN_EMAIL", default="admin@example.com").strip(),
            first_name=config("DEMO_ADMIN_FIRST_NAME", default="Admin").strip(),
            last_name=config("DEMO_ADMIN_LAST_NAME", default="User").strip(),
            role=getattr(user_model.Role, "ADMIN", None) if hasattr(user_model, "Role") else None,
            is_staff=True,
            is_superuser=True,
        )

        demo_role = config("DEMO_USER_ROLE", default="seller").strip().lower()
        if hasattr(user_model, "Role"):
            allowed_roles = {choice for choice, _label in user_model.Role.choices}
            if demo_role not in allowed_roles:
                demo_role = user_model.Role.SELLER

        self.ensure_user(
            user_model=user_model,
            label="Demo user",
            username=config("DEMO_USER_USERNAME", default="seller").strip(),
            password=config("DEMO_USER_PASSWORD", default="seller123").strip(),
            email=config("DEMO_USER_EMAIL", default="seller@example.com").strip(),
            first_name=config("DEMO_USER_FIRST_NAME", default="Demo").strip(),
            last_name=config("DEMO_USER_LAST_NAME", default="Seller").strip(),
            role=demo_role if hasattr(user_model, "Role") else None,
            is_staff=False,
            is_superuser=False,
        )

    def ensure_user(self, user_model, label, username, password, email, first_name, last_name, role, is_staff, is_superuser):
        if not username or not password:
            self.stderr.write(self.style.ERROR(f"{label}: username va password bo'sh bo'lmasligi kerak."))
            return

        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "is_staff": is_staff,
                "is_superuser": is_superuser,
            },
        )

        dirty = created

        if user.email != email:
            user.email = email
            dirty = True
        if user.first_name != first_name:
            user.first_name = first_name
            dirty = True
        if user.last_name != last_name:
            user.last_name = last_name
            dirty = True
        if hasattr(user, "role") and role is not None and user.role != role:
            user.role = role
            dirty = True
        if user.is_staff != is_staff:
            user.is_staff = is_staff
            dirty = True
        if user.is_superuser != is_superuser:
            user.is_superuser = is_superuser
            dirty = True

        user.set_password(password)
        dirty = True

        if dirty:
            user.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f"{label} yaratildi: {username}"))
        else:
            self.stdout.write(self.style.SUCCESS(f"{label} tayyorlandi: {username}"))
