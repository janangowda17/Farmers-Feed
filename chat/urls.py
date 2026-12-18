from django.urls import path
from . import views

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('unread/', views.unread_api, name='unread_count'),
    path('start/<int:post_id>/', views.start_chat, name='start_chat'),
    path('<int:pk>/', views.chat_room, name='chat_room'),
    path('<int:pk>/send/', views.chat_send, name='chat_send'),
    path('<int:pk>/poll/', views.chat_poll, name='chat_poll'),
]