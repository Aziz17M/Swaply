from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db.models import Avg
from skills.models import Skill
from skills.serializers import SkillSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    skills_offered = SkillSerializer(many=True, read_only=True)
    skills_wanted = SkillSerializer(many=True, read_only=True)
    skills_offered_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=Skill.objects.all(),
        source='skills_offered'
    )
    skills_wanted_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=Skill.objects.all(),
        source='skills_wanted'
    )
    reputation_score = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'bio', 'location', 'avatar',
            'skills_offered', 'skills_offered_ids',
            'skills_wanted', 'skills_wanted_ids',
            'reputation_score',
        ]
        read_only_fields = ['id']

    def get_reputation_score(self, obj):
        result = obj.reviews_received.aggregate(avg=Avg('rating'))
        avg = result['avg']
        if avg is None:
            return None
        return round(avg, 1)


class MatchSerializer(serializers.Serializer):
    """Wraps a UserSerializer result with a compatibility score."""
    user  = UserSerializer(read_only=True)
    score = serializers.FloatField(read_only=True)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
