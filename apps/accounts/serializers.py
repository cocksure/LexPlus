"""Сериализаторы для API аккаунтов."""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор профиля пользователя."""

    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'phone', 'language',
            'subscription_type', 'questions_left', 'is_verified',
            'avatar', 'date_joined',
        ]
        read_only_fields = ['id', 'email', 'subscription_type', 'questions_left', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации."""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'full_name', 'phone', 'language', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'Пароли не совпадают'})
        return data

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
