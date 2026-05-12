from django.db import models
from django.conf import settings
from swaps.models import SwapRequest


class Message(models.Model):
    swap = models.ForeignKey(
        SwapRequest, related_name='messages', on_delete=models.CASCADE
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='sent_messages', on_delete=models.CASCADE
    )
    content = models.TextField(blank=True)
    # Optional resource link
    resource_url = models.URLField(blank=True)
    resource_label = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'[Swap {self.swap_id}] {self.sender}: {self.content[:40]}'
