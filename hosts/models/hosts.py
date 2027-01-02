"""
Host authentication models for the SocialHub platform.
"""

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _
from hosts.managers import HostManager


class Host(AbstractBaseUser, PermissionsMixin):
    """
    Custom host model using email as the primary identifier.
    """

    google_sub = models.CharField(max_length=100, unique=True, blank=True, null=True)
    email = models.EmailField(
        _("email address"),
        unique=True,
        error_messages={
            "unique": _("A host with this email already exists."),
        },
    )
    full_name = models.CharField(_("full_name"), max_length=150, blank=True)

    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the host can log into this admin site."),
    )
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this host should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )

    avatar = models.URLField(null=True, blank=True)

    objects = HostManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        verbose_name = _("Host")
        verbose_name_plural = _("hosts")

    def __str__(self):
        return str(self.email)
