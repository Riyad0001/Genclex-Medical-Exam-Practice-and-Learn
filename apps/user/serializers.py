from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from .models import UserProfile
User = get_user_model()


#----------------------------- User Serializer ------------------------#
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password', 'confirm_password']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError({"email": "Email already exists"})
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"error": "Passwords do not match"})

        validate_password(attrs['password'])
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')

        user = User.objects.create_user(
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            password=validated_data['password']
        )

        user.is_active = False
        user.save()

        return user


#----------------------------- User Profile Serializer ------------------------#

class UserProfileSerializer(serializers.ModelSerializer):
    program_display = serializers.CharField(read_only=True)
    country_display = serializers.CharField(read_only=True)
    about_us_display = serializers.CharField(read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            
            "program", "program_display",
            "university",
            "country", "country_display",
            "about_us", "about_us_display"]

#----------------------------- Forgot Password Serializer ------------------------#

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


#----------------------------- New Password Serializer----------------------------#

class SetNewPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField()
    password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    

#---------------------------- Google Login Serializer----------------------------#

class GoogleLoginSerializer(serializers.Serializer):
    id_token = serializers.CharField()
    

