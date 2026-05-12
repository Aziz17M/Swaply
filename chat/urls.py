from django.urls import path
from .views import MessageListCreateView

urlpatterns = [
    path('<int:swap_id>/messages/', MessageListCreateView.as_view(), name='chat-messages'),
]
