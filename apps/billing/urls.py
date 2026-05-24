from django.urls import path
from . import views

urlpatterns = [
    path('plans/', views.plans_view, name='plans'),
    path('checkout/<int:plan_id>/', views.checkout_view, name='checkout'),
    path('webhook/payme/', views.payme_webhook, name='payme-webhook'),
    path('webhook/click/', views.click_webhook, name='click-webhook'),
]
