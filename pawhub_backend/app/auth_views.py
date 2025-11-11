from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile


# ✅ Helper function — generate JWT tokens
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


# 🟢 Register View (Updated — cleaner & auto role="Buyer")
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        email = request.data.get("email")
        password = request.data.get("password")
        phone = request.data.get("phone")

        # 🔍 Basic validations
        if not username or not email or not password:
            return Response({"error": "All fields are required."}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({"error": "Username already exists."}, status=400)

        if User.objects.filter(email=email).exists():
            return Response({"error": "Email already exists."}, status=400)

        # ✅ Always set role as Buyer
        user = User.objects.create_user(username=username, email=email, password=password)
        profile = UserProfile.objects.create(user=user, phone=phone, role="Buyer")

        tokens = get_tokens_for_user(user)

        return Response({
            "msg": "Registration successful ✅",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": profile.role,
            },
            "tokens": tokens
        }, status=status.HTTP_201_CREATED)


# 🟣 Login View
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"error": "Username and password are required."}, status=400)

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "Invalid username."}, status=400)

        if not user.check_password(password):
            return Response({"error": "Invalid password."}, status=400)

        # ✅ Fetch profile (role always synced)
        profile, _ = UserProfile.objects.get_or_create(user=user)

        tokens = get_tokens_for_user(user)

        return Response({
            "msg": "Login successful ✅",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": profile.role,
            },
            "tokens": tokens
        }, status=status.HTTP_200_OK)
