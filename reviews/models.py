from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from swaps.models import SwapRequest


class Review(models.Model):
    swap = models.ForeignKey(
        SwapRequest, related_name='reviews', on_delete=models.CASCADE
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='reviews_given', on_delete=models.CASCADE
    )
    reviewee = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='reviews_received', on_delete=models.CASCADE
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # One review per reviewer per swap
        unique_together = ('swap', 'reviewer')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.reviewer} → {self.reviewee}: {self.rating}★'
