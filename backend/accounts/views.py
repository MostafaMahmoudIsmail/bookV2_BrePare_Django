from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from django.db import IntegrityError
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
# add to the imports at the top
from .serializers import RegisterSerializer, CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

class HealthCheckAPIView(APIView) :
    permission_classes = [AllowAny]


    def get(self, request):
        return Response(
            {
                "status" : "OK",
                "message" : "API is alive, DRF + JWT are wired."
            }
        )
    

class RegisterAPIView(APIView) : 
    permission_classes = [AllowAny]
    def post(self, request) : 
        data = request.data or {}
        username = (data.get("username") or "").strip()
        password = (data.get("password") or "")
        email = (data.get("email") or "").strip()


        errors = {}
        if not username:
            errors["username"] = "Username is required."
        if not password or len(password) < 6:
            errors["password"] = "Password must be at least 6 characters."
        if email and "@" not in email:
            errors["email"] = "Email must contain '@'."
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.create_user(
                username=username, password=password, email=email
            )

        except IntegrityError:
            return Response(
                {"errors" : {"username": "This username is already taken."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "detail": "User registered successfully. Use /api/auth/token/ to log in.",
            },
            status=status.HTTP_201_CREATED,
        )
class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "register"

    def post(self, request) : 
        serializer =  RegisterSerializer(data = request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    **serializer.data,
                    "detail": "User registered successfully. Use /api/auth/login/ to log in.",
                },
                status=status.HTTP_201_CREATED,
            )
        
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)



class WhoAmIAPIView(APIView) : 
    permission_classes = [IsAuthenticated]

    def get(self, request) : 
        user = request.user
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
            },
            status=status.HTTP_200_OK,
        )
    
class CustomTokenObtainPairView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer
    throttle_scope = "login"
    