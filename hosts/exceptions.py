from rest_framework.exceptions import APIException


class StateNotFound(APIException):
    status_code = 400


class IdTokenNotFound(APIException):
    status_code = 400


class GoogleTokenRefreshError(APIException):
    status_code = 502
    default_detail = "Failed to refresh Google credentials."
    default_code = "google_token_refresh_failed"
