from rest_framework import generics, viewsets, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer, MatchSerializer
from .matching import compute_matches

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.prefetch_related(
        'skills_offered', 'skills_wanted', 'reviews_received'
    ).all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticatedOrReadOnly()]
        return [permissions.IsAuthenticated()]

    def get_object(self):
        pk = self.kwargs.get('pk')
        if pk == 'me':
            return self.request.user
        return super().get_object()


class MatchingView(APIView):
    """
    GET /api/users/matching/?limit=10
    Returns users sorted by compatibility score with the authenticated user.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        limit = min(int(request.query_params.get('limit', 20)), 50)
        matches = compute_matches(request.user, limit=limit)
        data = MatchSerializer(
            [{'user': u, 'score': s} for u, s in matches],
            many=True,
            context={'request': request}
        ).data
        return Response(data)
