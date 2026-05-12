from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)
    reviewee_username = serializers.CharField(source='reviewee.username', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'swap', 'reviewer', 'reviewer_username',
                  'reviewee', 'reviewee_username', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'reviewer', 'reviewer_username',
                            'reviewee', 'reviewee_username', 'created_at']

    def validate(self, data):
        request = self.context['request']
        swap = data['swap']
        reviewee = data['reviewee']

        # Must be a participant
        if request.user not in (swap.sender, swap.receiver):
            raise serializers.ValidationError('You are not a participant of this swap.')
        # Swap must be completed
        if swap.status != 'completed':
            raise serializers.ValidationError('You can only review completed swaps.')
        # Reviewee must be the other participant
        other = swap.receiver if request.user == swap.sender else swap.sender
        if reviewee != other:
            raise serializers.ValidationError('Invalid reviewee.')
        return data

    def create(self, validated_data):
        validated_data['reviewer'] = self.context['request'].user
        return super().create(validated_data)
