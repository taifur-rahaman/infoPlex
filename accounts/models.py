"""
Our own User model.

Django's built-in user logs in with a "username". Students would rather use
their email, so we replace username with email. We do this at the very start
of the project, because changing the user model later is painful.
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Tells Django how to create users when there is no username."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("An email address is required.")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)  # stores a secure hash, never the password
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra["is_staff"] = True
        extra["is_superuser"] = True
        return self._create_user(email, password, **extra)


class User(AbstractUser):
    username = None  # removed: we use email instead
    email = models.EmailField("email address", unique=True)
    phone = models.CharField(max_length=20, blank=True, help_text="Used to match bKash payments.")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # asked by `createsuperuser` besides email & password

    objects = UserManager()

    def __str__(self):
        return self.get_full_name() or self.email

    @property
    def display_name(self):
        return self.first_name or self.email.split("@")[0]

    @property
    def initials(self):
        name = self.get_full_name().strip() or self.email
        parts = name.split()
        return "".join(p[0] for p in parts[:2]).upper()
