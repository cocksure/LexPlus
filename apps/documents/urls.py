from django.urls import path
from . import views

urlpatterns = [
    path('', views.document_list, name='document-list'),
    path('create/', views.document_create, name='document-create'),
    path('create/ai/', views.document_create_ai, name='document-create-ai'),
    path('create/<str:template_type>/', views.document_create, name='document-create-type'),
    path('<uuid:pk>/', views.document_detail, name='document-detail'),
    path('<uuid:pk>/delete/', views.document_delete, name='document-delete'),
    path('<uuid:pk>/download/<str:fmt>/<str:lang>/', views.document_download, name='document-download'),
]
