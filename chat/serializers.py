from rest_framework import serializers
from .models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.CharField(source='sender.username', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'swap', 'sender', 'sender_username',
                  'content', 'resource_url', 'resource_label', 'created_at']
        read_only_fields = ['id', 'swap', 'sender', 'sender_username', 'created_at']

    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)
