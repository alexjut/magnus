from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom TokenObtainPairSerializer that accepts email instead of username.
    Works with core.auth_backends.EmailBackend for email authentication.
    """
    # Remove default username field and add email field
    username_field = 'email'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove 'username' field
        self.fields.pop('username', None)
        # Add 'email' field
        self.fields['email'] = serializers.EmailField()
    
    def validate(self, attrs):
        # Get credentials
        email = attrs.get('email')
        password = attrs.get('password')
        
        # Authenticate using email (EmailBackend will handle this)
        user = authenticate(
            request=self.context.get('request'),
            username=email,  # EmailBackend uses 'username' param for email
            password=password
        )
        
        if not user:
            raise serializers.ValidationError(
                _('No active account found with the given credentials'),
                code='no_active_account',
            )
        
        # Generate tokens
        refresh = self.get_token(user)
        
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
