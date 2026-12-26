from urllib.parse import urlencode
from django.conf import settings
from hosts.tokens import generate_random_token, create_pkce_pair
from django.core.cache import cache
from hosts.exceptions import StateNotFound, IdTokenNotFound, GoogleTokenRefreshError
import requests
from loguru import logger
from hosts.setup_account import get_tokens_for_host
from hosts.parse_user_data import parse_google_id_token
from hosts.models import Host, GoogleCredentials
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from common import send_request


class GoogleOauthService:
    AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    UserinfoEndpoint = "https://openidconnect.googleapis.com/v1/userinfo"
    BASE_URL = settings.FRONTEND_URL
    CLIENT_ID = settings.GOOGLE_CLIENT_ID
    CLIENT_SECRET = settings.GOOGLE_CLIENT_SECRET
    REDIRECT_URI = f"{BASE_URL}/google/callback"
    response_type = "code"
    SCOPE = [
        "openid",
        "email",
        "profile",
        "https://www.googleapis.com/auth/calendar",
    ]

    def __init__(self):
        pass

    def generate_code_challenge(self, state):
        code_verifier, code_challenge = create_pkce_pair(generate_random_token(32))
        cache.set(f"state:{state}", code_verifier)
        return code_challenge

    def generate_state(self):
        state = generate_random_token(24)
        return state

    def generate_auth_url(self):
        """ """

        state = self.generate_state()
        code_challenge = self.generate_code_challenge(state)
        query_params = {
            "client_id": self.CLIENT_ID,
            "redirect_uri": self.REDIRECT_URI,
            "response_type": "code",
            "scope": " ".join(self.SCOPE),
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
            "access_type": "offline",
            "prompt": "consent",
        }

        return f"{self.AUTHORIZATION_URL}?{urlencode(query_params)}"

    def _handle_cached_state(self, state):
        code_verifier = cache.get(f"state:{state}")
        if not code_verifier:
            raise StateNotFound("retry connection")
        cache.delete(f"state:{state}")
        return code_verifier

    def _exchange_code_for_tokens(self, code, code_verifier):
        # call to exchange code for token
        data = {
            "code": code,
            "code_verifier": code_verifier,
            "client_id": self.CLIENT_ID,
            "client_secret": self.CLIENT_SECRET,
            "redirect_uri": self.REDIRECT_URI,
            "grant_type": "authorization_code",
        }
        try:
            response = requests.post(self.TOKEN_URL, data=data, timeout=10)
            response.raise_for_status()
            tokens = response.json()
            logger.info(f"tokens are {tokens}")
            return tokens
        except requests.RequestException as e:
            raise IdTokenNotFound(f"Google token exchange failed: {e}")

    def _create_or_update_host(self, google_sub, full_name, email, avatar_url):
        host, created = Host.objects.update_or_create(
            google_sub=google_sub,
            defaults={
                "full_name": full_name,
                "email": email,
                "avatar": avatar_url,
            },
        )
        return host, created

    def _create_or_update_google_credenials(
        self, access_token, expires_at, refresh_token, host
    ):
        # sync with google auth model
        creds_defaults = {
            "access_token": access_token,
            "expires_at": expires_at,
        }
        if refresh_token:
            creds_defaults["refresh_token"] = refresh_token

        google_calendar, _ = GoogleCredentials.objects.update_or_create(
            host=host,
            defaults=creds_defaults,
        )
        return google_calendar, _

    def _create_google_calendar(self, *, host_id, google_credentials_id):
        from bookings.celery_tasks import create_google_calendar

        create_google_calendar.delay(host_id, google_credentials_id)

    def _get_tokens(self, tokens):
        id_token = tokens.get("id_token")
        if not id_token:
            raise ValueError("Missing id_token from token response")
        refresh_token = tokens.get("refresh_token")
        access_token = tokens.get("access_token")
        expires_in = tokens.get("expires_in")
        expires_at = timezone.now() + timedelta(seconds=expires_in)
        return id_token, refresh_token, access_token, expires_at

    def _get_claims(self, claims):
        email_verified = claims.get("email_verified", False)
        email = claims.get("email")
        if not email or not email_verified:
            raise ValueError("Google account does not have a verified email address.")
        google_sub = claims["sub"]
        full_name = claims.get("name", "")
        avatar_url = claims.get("picture", "")
        return email, google_sub, full_name, avatar_url

    def handle_callback(self, state, code):

        code_verifier = self._handle_cached_state(state)

        tokens = self._exchange_code_for_tokens(code, code_verifier)

        id_token, refresh_token, access_token, expires_at = self._get_tokens(tokens)

        claims = parse_google_id_token(id_token, settings.GOOGLE_CLIENT_ID)
        email, google_sub, full_name, avatar_url = self._get_claims(claims)

        with transaction.atomic():
            host, created = self._create_or_update_host(
                google_sub, full_name, email, avatar_url
            )
            google_credential_instance, _ = self._create_or_update_google_credenials(
                access_token, expires_at, refresh_token, host
            )

            # if created:
            #     transaction.on_commit(
            #         lambda: self._create_google_calendar(
            #             host_id=host.id,
            #             google_credentials_id=google_credential_instance.id,
            #         )
            #     )

        # get refresh and access tokens
        return get_tokens_for_host(host)

    def refresh_google_credentials(self, refresh_token: str) -> dict:
        if not refresh_token:
            raise GoogleTokenRefreshError("No refresh token stored.")

        data = {
            "client_id": self.CLIENT_ID,
            "client_secret": self.CLIENT_SECRET,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
        try:
            response = requests.post(self.TOKEN_URL, data=data, timeout=10)
            if (
                response.status_code == 400
                and response.json().get("error") == "invalid_grant"
            ):
                raise GoogleTokenRefreshError("Refresh token revoked.")
            response.raise_for_status()
            tokens = response.json()
        except requests.RequestException as e:
            raise GoogleTokenRefreshError(f"Google refresh failed: {e}") from e

        return {
            "access_token": tokens["access_token"],
            "expires_at": timezone.now() + timedelta(seconds=int(tokens["expires_in"])),
            "refresh_token": tokens.get("refresh_token"),  # may be None — fine
        }
