"""
Custom host manager for email-based authentication.
"""

from django.contrib.auth.models import BaseUserManager


class HostManager(BaseUserManager):
    """Manager for Host model with email as the primary identifier."""

    def create_host(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required")

        email = self.normalize_email(email).strip().lower()
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        host = self.model(email=email, **extra_fields)
        if password:
            host.set_password(password)
        host.save(using=self._db)
        return host

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_host(email, password, **extra_fields)
