"""
Helper to create notifications from anywhere in the codebase.
Usage:
    from notifications.utils import notify
    notify(user, 'swap_received', 'New swap request', 'Alice wants to swap Python for Guitar', link='dashboard.html#received')
"""
from .models import Notification


def notify(recipient, kind, title, body='', link=''):
    Notification.objects.create(
        recipient=recipient,
        kind=kind,
        title=title,
        body=body,
        link=link,
    )
