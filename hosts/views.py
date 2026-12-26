from django.shortcuts import render
from hosts.google_auth import GoogleOauthService
from rest_framework.generics import GenericAPIView
from rest_framework import status
from rest_framework.response import Response
from loguru import logger
from hosts.serializers import GoogleCallbackSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated

# Create your views here.


class GoogleAuthAPIView(GenericAPIView):
    def get(self, request, *args, **kwargs):
        auth_url = GoogleOauthService().generate_auth_url()
        return Response({"auth_url": auth_url}, status=status.HTTP_200_OK)


class GoogleCallbackAPIView(GenericAPIView):
    serializer_class = GoogleCallbackSerializer

    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        state = serializer.validated_data["state"]
        code = serializer.validated_data["code"]
        tokens = GoogleOauthService().handle_callback(state, code)
        return Response(
            {
                "refresh_token": tokens["refresh"],
                "access_token": tokens["access"],
            },
            status=status.HTTP_200_OK,
        )
