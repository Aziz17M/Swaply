from django.contrib import admin
from .models import SwapRequest


@admin.register(SwapRequest)
class SwapRequestAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'skill_offered', 'skill_wanted', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['sender__username', 'receiver__username']
