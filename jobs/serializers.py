from rest_framework import serializers
from .models import Job

class JobSerializer(serializers.ModelSerializer):
    recruiter_username = serializers.CharField(source='recruiter.username', read_only=True)

    class Meta:
        model = Job
        fields = ['id', 'title', 'description', 'company', 'location', 'posted_at', 
                 'is_remote', 'salary', 'recruiter', 'recruiter_username']
        read_only_fields = ['recruiter']

    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Title too short")
        return value

    def create(self, validated_data):
        # Ensure recruiter is set to the current user
        user = self.context['request'].user
        validated_data['recruiter'] = user
        return super().create(validated_data)

    