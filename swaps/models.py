from django.db import models
from django.conf import settings
from skills.models import Skill


class SwapRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        REJECTED = 'rejected', 'Rejected'
        COMPLETED = 'completed', 'Completed'

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='sent_swaps', on_delete=models.CASCADE
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='received_swaps', on_delete=models.CASCADE
    )
    skill_offered = models.ForeignKey(
        Skill, related_name='offered_in_swaps', on_delete=models.CASCADE
    )
    skill_wanted = models.ForeignKey(
        Skill, related_name='wanted_in_swaps', on_delete=models.CASCADE
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.sender} → {self.receiver} ({self.status})'
