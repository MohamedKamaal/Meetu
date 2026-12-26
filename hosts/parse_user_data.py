# hosts/parse_user_data.py

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token


def parse_google_id_token(raw_id_token: str, client_id: str) -> dict:
    if not raw_id_token:
        raise ValueError("Missing id_token")

    claims = id_token.verify_oauth2_token(
        raw_id_token,
        google_requests.Request(),
        audience=client_id,
        clock_skew_in_seconds=60,  # Increased to cover the observed ~32s+ drift
    )
    return claims
