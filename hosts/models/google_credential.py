from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from hosts.exceptions import GoogleTokenRefreshError


from django.contrib.auth import get_user_model

Host = get_user_model()


class GoogleCredentials(models.Model):
    host = models.OneToOneField(
        Host, on_delete=models.PROTECT, related_name="connection"
    )
    refresh_token = models.CharField(max_length=200, null=True, blank=True)
    access_token = models.CharField(max_length=200)
    expires_at = models.DateTimeField()

    @property
    def is_access_token_active(self):
        return self.expires_at > timezone.now()

    def refresh_tokens(self):
        from hosts.google_auth import GoogleOauthService

        if not self.refresh_token:
            raise GoogleTokenRefreshError("No refresh token stored.")
        creds = GoogleOauthService().refresh_google_credentials(self.refresh_token)
        self.access_token = creds.get("access_token")
        if creds.get("refresh_token"):
            self.refresh_token = creds["refresh_token"]
        self.expires_at = creds.get("expires_at")
        self.save(update_fields=["refresh_token", "access_token", "expires_at"])
        return self.access_token

    def get_valid_access_token(self):
        if not self.is_access_token_active:
            return self.refresh_tokens()
        return self.access_token

    def __str__(self):
        return f"{self.host} google connection {'active' if self.is_access_token_active else 'expired'}"

    class Meta:
        verbose_name = "GoogleCredential"
        verbose_name_plural = "GoogleCredentials"
