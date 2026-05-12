from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import SwapRequest
from .serializers import SwapRequestSerializer
from notifications.utils import notify


class SwapRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = SwapRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return SwapRequest.objects.filter(
            Q(sender=user) | Q(receiver=user)
        ).select_related('sender', 'receiver', 'skill_offered', 'skill_wanted')

    def perform_create(self, serializer):
        swap = serializer.save()
        try:
            notify(
                recipient=swap.receiver,
                kind='swap_received',
                title=f'{swap.sender.username} sent you a swap request',
                body=f'Offering {swap.skill_offered.name} · Wants {swap.skill_wanted.name}',
                link='dashboard.html#received',
            )
        except Exception:
            pass  # Never let notification failure break swap creation


class SwapRequestDetailView(generics.RetrieveAPIView):
    serializer_class = SwapRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return SwapRequest.objects.filter(
            Q(sender=user) | Q(receiver=user)
        ).select_related('sender', 'receiver', 'skill_offered', 'skill_wanted')


class SwapActionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_swap(self, pk):
        return get_object_or_404(SwapRequest, pk=pk)

    def patch(self, request, pk, action):
        swap = self._get_swap(pk)

        if action == 'accept':
            if request.user != swap.receiver:
                return Response({'detail': 'Only the receiver can accept this request.'}, status=status.HTTP_403_FORBIDDEN)
            if swap.status != SwapRequest.Status.PENDING:
                return Response({'detail': 'Only pending requests can be accepted.'}, status=status.HTTP_400_BAD_REQUEST)
            swap.status = SwapRequest.Status.ACCEPTED
            swap.save()
            try:
                notify(swap.sender, 'swap_accepted',
                       f'{swap.receiver.username} accepted your swap request',
                       f'{swap.skill_offered.name} ↔ {swap.skill_wanted.name}',
                       link=f'chat.html?swap={swap.id}')
            except Exception:
                pass

        elif action == 'reject':
            if request.user != swap.receiver:
                return Response({'detail': 'Only the receiver can reject this request.'}, status=status.HTTP_403_FORBIDDEN)
            if swap.status != SwapRequest.Status.PENDING:
                return Response({'detail': 'Only pending requests can be rejected.'}, status=status.HTTP_400_BAD_REQUEST)
            swap.status = SwapRequest.Status.REJECTED
            swap.save()
            try:
                notify(swap.sender, 'swap_rejected',
                       f'{swap.receiver.username} declined your swap request',
                       f'{swap.skill_offered.name} ↔ {swap.skill_wanted.name}',
                       link='dashboard.html')
            except Exception:
                pass

        elif action == 'complete':
            if request.user not in (swap.sender, swap.receiver):
                return Response({'detail': 'Not a participant of this swap.'}, status=status.HTTP_403_FORBIDDEN)
            if swap.status != SwapRequest.Status.ACCEPTED:
                return Response({'detail': 'Only accepted swaps can be marked as completed.'}, status=status.HTTP_400_BAD_REQUEST)
            swap.status = SwapRequest.Status.COMPLETED
            swap.save()
            other = swap.receiver if request.user == swap.sender else swap.sender
            try:
                notify(other, 'swap_completed',
                       f'{request.user.username} marked the swap as completed',
                       f'{swap.skill_offered.name} ↔ {swap.skill_wanted.name}',
                       link='dashboard.html')
            except Exception:
                pass

        else:
            return Response({'detail': 'Invalid action.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = SwapRequestSerializer(swap, context={'request': request})
        return Response(serializer.data)
