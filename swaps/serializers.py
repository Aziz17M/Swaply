from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import SwapRequest
from skills.models import Skill
from skills.serializers import SkillSerializer

User = get_user_model()


class SwapUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'avatar']


class SwapRequestSerializer(serializers.ModelSerializer):
    sender = SwapUserSerializer(read_only=True)
    receiver = SwapUserSerializer(read_only=True)
    receiver_id = serializers.PrimaryKeyRelatedField(
        write_only=True, queryset=User.objects.all(), source='receiver'
    )
    skill_offered = SkillSerializer(read_only=True)
    skill_offered_id = serializers.PrimaryKeyRelatedField(
        write_only=True, queryset=Skill.objects.all(), source='skill_offered'
    )
    skill_wanted = SkillSerializer(read_only=True)
    skill_wanted_id = serializers.PrimaryKeyRelatedField(
        write_only=True, queryset=Skill.objects.all(), source='skill_wanted'
    )

    class Meta:
        model = SwapRequest
        fields = [
            'id', 'sender', 'receiver', 'receiver_id',
            'skill_offered', 'skill_offered_id',
            'skill_wanted', 'skill_wanted_id',
            'status', 'message', 'created_at',
        ]
        read_only_fields = ['id', 'sender', 'status', 'created_at']

    def validate(self, data):
        request = self.context['request']
        receiver = data.get('receiver')
        if receiver == request.user:
            raise serializers.ValidationError("You can't send a swap request to yourself.")
        return data

    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)
