
from django.contrib import messages
from django.shortcuts import redirect
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from .models import CustomUser

class NoDuplicateEmailSocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):

        # Allow existing Google users to log in
        if sociallogin.is_existing:
            return

        email = (sociallogin.user.email or '').strip().lower()

        if not email:
            return

        # Check whether email already exists in normal signup
        existing_user = CustomUser.objects.filter(
            email__iexact=email
        ).first()

        if existing_user:
            messages.error(
                request,
                'This email is already registered. Please login using your email and password.'
            )

            raise ImmediateHttpResponse(
                redirect('login')
            )
