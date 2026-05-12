from rest_framework import generics, permissions
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer
from notifications.utils import notify


class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user_id = self.request.query_params.get('user')
        if user_id:
            return Review.objects.filter(reviewee_id=user_id)
        return Review.objects.filter(reviewee=self.request.user)

    def perform_create(self, serializer):
        review = serializer.save()
        try:
            stars = '★' * review.rating + '☆' * (5 - review.rating)
            notify(
                recipient=review.reviewee,
                kind='review_received',
                title=f'{review.reviewer.username} left you a review',
                body=f'{stars}  {review.comment[:80]}' if review.comment else stars,
                link='profile.html',
            )
        except Exception:
            pass
