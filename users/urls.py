from django.urls import path
from users.views import GoogleAuthAPIView, GoogleCallbackAPIView
from rest_framework_simplejwt.views import TokenBlacklistView

from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("google/auth", GoogleAuthAPIView.as_view(), name="google-auth"),
    path("google/callback", GoogleCallbackAPIView.as_view(), name="google-callback"),
    path("logout/", TokenBlacklistView.as_view(), name="token_blacklist"),
    path("refresh-token/", TokenRefreshView.as_view(), name="token_refresh"),
]
