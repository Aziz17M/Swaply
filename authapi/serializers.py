from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from django.db.models import Avg
from skills.models import Skill
from skills.serializers import SkillSerializer

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        read_only_fields = ['id']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials.')
        if not user.is_active:
            raise serializers.ValidationError('Account is disabled.')
        data['user'] = user
        return data


class ProfileSerializer(serializers.ModelSerializer):
    skills_offered = SkillSerializer(many=True, read_only=True)
    skills_wanted = SkillSerializer(many=True, read_only=True)
    skills_offered_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True,
        queryset=Skill.objects.all(), source='skills_offered', required=False
    )
    skills_wanted_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True,
        queryset=Skill.objects.all(), source='skills_wanted', required=False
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
        read_only_fields = ['id', 'username', 'email']

    def get_reputation_score(self, obj):
        result = obj.reviews_received.aggregate(avg=Avg('rating'))
        avg = result['avg']
        if avg is None:
            return None
        return round(avg, 1)
