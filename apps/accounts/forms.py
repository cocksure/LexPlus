"""Формы для аутентификации и профиля пользователя."""
from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from phonenumber_field.formfields import PhoneNumberField

User = get_user_model()


class RegistrationForm(forms.ModelForm):
    """Форма регистрации нового пользователя."""
    password1 = forms.CharField(
        label=_('Пароль'),
        widget=forms.PasswordInput(attrs={
            'class': 'input-field',
            'placeholder': _('Минимум 8 символов'),
            'autocomplete': 'new-password',
        }),
    )
    password2 = forms.CharField(
        label=_('Повторите пароль'),
        widget=forms.PasswordInput(attrs={
            'class': 'input-field',
            'placeholder': _('Повторите пароль'),
        }),
    )

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone', 'language']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'input-field', 'placeholder': _('Ваше полное имя')}),
            'email': forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'example@mail.com'}),
            'phone': forms.TextInput(attrs={'class': 'input-field', 'placeholder': '+998 90 123 45 67'}),
            'language': forms.Select(attrs={'class': 'input-field'}),
        }

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError(_('Пароли не совпадают'))
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    """Форма входа по email или телефону."""
    login = forms.CharField(
        label=_('Email или телефон'),
        widget=forms.TextInput(attrs={
            'class': 'input-field',
            'placeholder': 'email@mail.com или +998...',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label=_('Пароль'),
        widget=forms.PasswordInput(attrs={
            'class': 'input-field',
            'placeholder': _('Ваш пароль'),
        }),
    )
    remember_me = forms.BooleanField(required=False, label=_('Запомнить меня'))


class ProfileForm(forms.ModelForm):
    """Форма редактирования профиля."""
    class Meta:
        model = User
        fields = ['full_name', 'phone', 'language', 'avatar']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'input-field'}),
            'phone': forms.TextInput(attrs={'class': 'input-field'}),
            'language': forms.Select(attrs={'class': 'input-field'}),
            'avatar': forms.FileInput(attrs={'class': 'hidden', 'id': 'avatar-upload'}),
        }


class PhoneVerificationForm(forms.Form):
    """Форма подтверждения номера телефона."""
    code = forms.CharField(
        label=_('Код из SMS'),
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'input-field text-center text-2xl tracking-widest',
            'placeholder': '______',
            'inputmode': 'numeric',
            'autocomplete': 'one-time-code',
        }),
    )
