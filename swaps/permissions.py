from rest_framework.permissions import BasePermission


class IsSwapParticipant(BasePermission):
    """Allows access only to the sender or receiver of the swap."""

    def has_object_permission(self, request, view, obj):
        return request.user in (obj.sender, obj.receiver)


class IsSwapReceiver(BasePermission):
    """Only the receiver can accept or reject."""

    def has_object_permission(self, request, view, obj):
        return request.user == obj.receiver


class IsSwapSenderOrReceiver(BasePermission):
    """Either party can mark as completed."""

    def has_object_permission(self, request, view, obj):
        return request.user in (obj.sender, obj.receiver)
