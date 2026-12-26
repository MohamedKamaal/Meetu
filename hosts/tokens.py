import base64
import hashlib
import secrets


def generate_random_token(nbytes: int = 32) -> str:
    # 32 random bytes -> 43-char URL-safe string (meets PKCE min length & entropy)
    return secrets.token_urlsafe(nbytes)


def create_pkce_pair(verifier: str) -> tuple[str, str]:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge
