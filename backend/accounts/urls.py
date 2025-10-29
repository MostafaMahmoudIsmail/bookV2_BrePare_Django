from django.urls import path
from .views import *


urlpatterns = [
        path('health/', HealthCheckAPIView.as_view(), name='health'),
        path('auth/register/', RegisterAPIView.as_view(), name='register'),
        path('auth/whoami/',WhoAmIAPIView.as_view(), name='whoami'),
        path('auth/login/', CustomTokenObtainPairView.as_view(), name= 'custom_login')
]
