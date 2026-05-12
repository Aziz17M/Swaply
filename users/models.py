from django.contrib.auth.models import AbstractUser
from django.db import models
from skills.models import Skill


class User(AbstractUser):
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    avatar = models.URLField(blank=True)
    skills_offered = models.ManyToManyField(
        Skill,
        related_name='offered_by',
        blank=True,
    )
    skills_wanted = models.ManyToManyField(
        Skill,
        related_name='wanted_by',
        blank=True,
    )

    def __str__(self):
        return self.username
