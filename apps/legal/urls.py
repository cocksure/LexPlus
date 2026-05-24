from django.urls import path
from . import views

urlpatterns = [
    path('', views.law_list, name='law-list'),
    path('<int:pk>/', views.law_detail, name='law-detail'),
]
