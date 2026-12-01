from urllib.parse import urlencode
from django.conf import settings
from users.tokens import generate_random_token, create_pkce_pair
from django.core.cache import cache
from users.exceptions import StateNotFound, IdTokenNotFound, GoogleTokenRefreshError
import requests
from loguru import logger
from users.setup_account import get_tokens_for_user
from users.parse_user_data import parse_google_id_token
from users.models import User, GoogleCredentials
from django.db import transaction
from django.utils import timezone
from datetime import timedelta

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


def generate_code_challenge(state):
    code_verifier, code_challenge = create_pkce_pair(generate_random_token(32))
    cache.set(f"state:{state}", code_verifier)
    return code_challenge
    # cache them


def generate_state():
    state = generate_random_token(24)
    return state


def generate_auth_url():
    """ """

    state = generate_state()
    code_challenge = generate_code_challenge(state)
    query_params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPE),
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",
        "prompt": "consent",
    }

    return f"{AUTHORIZATION_URL}?{urlencode(query_params)}"


def handle_callback(state, code):

    # check state is registered
    code_verifier = cache.get(f"state:{state}")
    if not code_verifier:
        raise StateNotFound("retry connection")
    # delete it
    cache.delete(f"state:{state}")

    # call to exchange code for token
    data = {
        "code": code,
        "code_verifier": code_verifier,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    try:
        response = requests.post(TOKEN_URL, data=data, timeout=10)
        response.raise_for_status()
        tokens = response.json()
    except requests.RequestException as e:
        raise IdTokenNotFound(f"Google token exchange failed: {e}")

    logger.info(f"tokens are {tokens}")
    refresh_token = tokens.get("refresh_token")
    access_token = tokens.get("access_token")
    expires_in = tokens.get("expires_in")
    expires_at = timezone.now() + timedelta(seconds=expires_in)
    id_token = tokens.get("id_token")
    if not id_token:
        raise ValueError("Missing id_token from token response")
    # sync with user model
    # get user info
    claims = parse_google_id_token(id_token, settings.GOOGLE_CLIENT_ID)

    google_sub = claims["sub"]
    email = claims.get("email")
    email_verified = claims.get("email_verified", False)
    full_name = claims.get("name", "")
    avatar_url = claims.get("picture", "")
    if not email or not email_verified:
        raise ValueError("Google account does not have a verified email address.")
    with transaction.atomic():
        user, created = User.objects.update_or_create(
            google_sub=google_sub,
            defaults={
                "full_name": full_name,
                "email": email,
                "avatar": avatar_url,
            },
        )
        if created:
            user.create_meeting_url()
        # sync with google auth model
        creds_defaults = {
            "access_token": access_token,
            "expires_at": expires_at,
        }
        if refresh_token:
            creds_defaults["refresh_token"]=refresh_token

        GoogleCredentials.objects.update_or_create(
            user=user,
            defaults=creds_defaults,
        )
    # get refresh and access tokens
    return get_tokens_for_user(user)



def refresh_google_credentials(refresh_token: str) -> dict:
    if not refresh_token:
        raise GoogleTokenRefreshError("No refresh token stored.")

    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }
    response = requests.post(TOKEN_URL, data=data, timeout=10)
    if response.status_code == 400 and response.json().get("error") == "invalid_grant":
        raise GoogleTokenRefreshError("Refresh token revoked.")
    response.raise_for_status()
    tokens = response.json()
    return {
        "access_token": tokens["access_token"],
        "expires_at": timezone.now() + timedelta(seconds=int(tokens["expires_in"])),
        "refresh_token": tokens.get("refresh_token"),  # may be None
    }