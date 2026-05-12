from django.urls import path
from .views import SwapRequestListCreateView, SwapRequestDetailView, SwapActionView

urlpatterns = [
    path('', SwapRequestListCreateView.as_view(), name='swap-list-create'),
    path('<int:pk>/', SwapRequestDetailView.as_view(), name='swap-detail'),
    path('<int:pk>/accept/',   SwapActionView.as_view(), {'action': 'accept'},   name='swap-accept'),
    path('<int:pk>/reject/',   SwapActionView.as_view(), {'action': 'reject'},   name='swap-reject'),
    path('<int:pk>/complete/', SwapActionView.as_view(), {'action': 'complete'}, name='swap-complete'),
]
