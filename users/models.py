"""
User authentication models for the SocialHub platform.
"""

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from users.managers import UserManager
from uuid import uuid4
from django.utils import timezone 


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model using email as the primary identifier.
    """

    email = models.EmailField(
        _("email address"),
        unique=True,
        error_messages={
            "unique": _("A user with this email already exists."),
        },
    )
    full_name = models.CharField(_("full_name"), max_length=150, blank=True)

    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into this admin site."),
    )
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this user should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )

    avatar = models.URLField(null=True, blank=True)
    timezone = models.CharField(max_length=50, default="UTC")
    locale = models.CharField(max_length=10, default="en-US")
    google_sub = models.CharField(max_length=100, unique=True, blank=True, null=True)
    meeting_url = models.URLField(max_length=100, unique=True, blank=True, null=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def create_meeting_url(self):
        meeting_url = f"{settings.BASE_URL}/meeting/{uuid4()}/"
        self.meeting_url = meeting_url
        self.save(update_fields=["meeting_url"])

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")

    def __str__(self):
        return self.email


class GoogleCredentials(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.PROTECT, related_name="connection"
    )
    refresh_token = models.CharField(max_length=200, null=True, blank=True)
    access_token = models.CharField(max_length=200)
    expires_at = models.DateTimeField()

    def is_access_token_active(self):
        return self.expires_at > timezone.now()

    def refresh_token(self):
        from users.google_auth import refresh_google_credentials
        
        creds = refresh_google_credentials(self.refresh_token) 
        self.access_token = creds.get("access_token")
        self.refresh_token = creds.get("refresh_token")
        self.expires_at = creds.get("expires_at")
        self.save(update_fields=["refresh_token","access_token","expires_at"])

    def get_valid_access_token

    def __str__(self):
        return f"{self.user} google connection {'active' if self.is_access_token_active else 'expired'}"