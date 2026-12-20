from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import IsActivePlayer
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)
from .services import AccountService


class HealthCheckView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"status": "ok"}, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        registered_user = AccountService.register_user(**serializer.validated_data)
        return Response(
            {
                "message": "User registered successfully",
                "user": UserProfileSerializer(registered_user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        authentication_payload = AccountService.authenticate_user(**serializer.validated_data)
        return Response(
            {
                "access_token": authentication_payload["access_token"],
                "refresh_token": authentication_payload["refresh_token"],
                "token_type": authentication_payload["token_type"],
                "user": UserProfileSerializer(authentication_payload["user"]).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request):
        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)


class MeProfileView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data, status=status.HTTP_200_OK)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated_user = AccountService.update_profile(request.user, serializer.validated_data)
        return Response(UserProfileSerializer(updated_user).data, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AccountService.change_password(request.user, **serializer.validated_data)
        return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)
