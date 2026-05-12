from django.db import models
from django.conf import settings


class Notification(models.Model):
    class Kind(models.TextChoices):
        SWAP_RECEIVED  = 'swap_received',  'New swap request'
        SWAP_ACCEPTED  = 'swap_accepted',  'Swap accepted'
        SWAP_REJECTED  = 'swap_rejected',  'Swap declined'
        SWAP_COMPLETED = 'swap_completed', 'Swap completed'
        REVIEW_RECEIVED = 'review_received', 'New review'
        MESSAGE_RECEIVED = 'message_received', 'New message'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='notifications',
        on_delete=models.CASCADE,
    )
    kind    = models.CharField(max_length=30, choices=Kind.choices)
    title   = models.CharField(max_length=200)
    body    = models.CharField(max_length=400, blank=True)
    # Optional deep-link (e.g. chat.html?swap=3)
    link    = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.kind}] → {self.recipient}: {self.title}'
