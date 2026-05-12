from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import RegisterView, UserViewSet, MatchingView

router = DefaultRouter()
router.register(r'profiles', UserViewSet, basename='user')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('matching/', MatchingView.as_view(), name='user-matching'),
] + router.urls
