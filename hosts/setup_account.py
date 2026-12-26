from rest_framework_simplejwt.tokens import RefreshToken


def get_tokens_for_host(host):

    refresh = RefreshToken.for_user(host)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }
