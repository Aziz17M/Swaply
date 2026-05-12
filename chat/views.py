from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from swaps.models import SwapRequest
from .models import Message
from .serializers import MessageSerializer


class MessageListCreateView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def _get_swap(self):
        swap = get_object_or_404(SwapRequest, pk=self.kwargs['swap_id'])
        user = self.request.user
        if user not in (swap.sender, swap.receiver):
            raise PermissionDenied('You are not a participant of this swap.')
        if swap.status not in (SwapRequest.Status.ACCEPTED, SwapRequest.Status.COMPLETED):
            raise PermissionDenied('Chat is only available for accepted or completed swaps.')
        return swap

    def get_queryset(self):
        swap = self._get_swap()
        return Message.objects.filter(swap=swap)

    def perform_create(self, serializer):
        swap = self._get_swap()
        serializer.save(sender=self.request.user, swap=swap)
