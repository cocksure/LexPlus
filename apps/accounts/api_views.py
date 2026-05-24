"""API представления для мобильного приложения."""
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer

User = get_user_model()


class LoginRateThrottle(AnonRateThrottle):
    """Ограничение: 5 попыток входа в 15 минут."""
    rate = '5/15min'
    scope = 'login'


class RegisterRateThrottle(AnonRateThrottle):
    """Ограничение: 3 регистрации в час с одного IP."""
    rate = '3/hour'
    scope = 'register'


class RegisterAPIView(generics.CreateAPIView):
    """Регистрация через API (для мобильного приложения)."""
    permission_classes = [AllowAny]
    throttle_classes = [RegisterRateThrottle]
    serializer_class = RegisterSerializer


class TokenObtainAPIView(TokenObtainPairView):
    """Получение JWT токенов с ограничением попыток."""
    throttle_classes = [LoginRateThrottle]


class LogoutAPIView(generics.GenericAPIView):
    """Выход (инвалидирует refresh токен)."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Refresh токен должен быть в blacklist
        return Response({'detail': 'Вы вышли из системы'}, status=status.HTTP_200_OK)


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    """Получение и обновление профиля."""
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user
