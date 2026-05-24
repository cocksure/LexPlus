from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_index, name='chat'),
    path('new/', views.new_conversation, name='chat-new'),
    path('history/', views.chat_history, name='chat-history'),
    path('<int:conversation_id>/', views.chat_index, name='chat-conversation'),
    path('<int:conversation_id>/send/', views.send_message, name='chat-send'),
    path('send/', views.send_message, name='chat-send-new'),
    path('<int:conversation_id>/delete/', views.delete_conversation, name='chat-delete'),
]
