from django.db import models


class Skill(models.Model):
    class Category(models.TextChoices):
        TECHNOLOGY = 'technology', 'Technology'
        ARTS = 'arts', 'Arts'
        MUSIC = 'music', 'Music'
        LANGUAGE = 'language', 'Language'
        SPORTS = 'sports', 'Sports'
        COOKING = 'cooking', 'Cooking'
        BUSINESS = 'business', 'Business'
        OTHER = 'other', 'Other'

    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, choices=Category.choices, default=Category.OTHER)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.name} ({self.get_category_display()})'
