from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'is_recruiter', 'is_jobseeker']

    def create(self, validate_data):
        user = User(
            username = validate_data['username'],
            email = validate_data['email'],
            is_recruiter = validate_data.get('is_recruiter', False),
            is_jobseeker = validate_data.get('is_jobseeker', True)
        )
        user.set_password(validate_data['password'])
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")

        if username and password:
            user = authenticate(username=username, password=password)
            if user:
                data["user"] = user
            else:
                raise serializers.ValidationError("Invalid credentials. Try again.")
        else:
            raise serializers.ValidationError("Both username and password are required.")

        return data