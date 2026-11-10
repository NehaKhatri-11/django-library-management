
from django.contrib import messages
from django.shortcuts import redirect

from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from .models import CustomUser


class NoDuplicateEmailSocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):

        # Get the action selected on the Login or Signup page
        action = request.session.pop('google_auth_intent', None)

        # If the user came from the Signup page, block an
        # already-linked Google account from registering again.
        if action == 'signup' and sociallogin.is_existing:
            messages.error(
                request,
                'This Gmail address already exists. Please login using Google.'
            )
            raise ImmediateHttpResponse(redirect('signup'))

        # Allow an existing linked Google account to log in
        if sociallogin.is_existing:
            return

        email = (sociallogin.user.email or '').strip().lower()

        if not email:
            messages.error(request, 'Google did not provide an email address.')
            raise ImmediateHttpResponse(redirect('login'))

        existing_user = CustomUser.objects.filter(
            email__iexact=email
        ).first()

        # GOOGLE SIGNUP
        if action == 'signup' and existing_user:
            messages.error(
                request,
                'This Gmail address already exists. Please login instead.'
            )
            raise ImmediateHttpResponse(redirect('signup'))

        # GOOGLE LOGIN
        if action == 'login':

            if not existing_user:
                messages.error(
                    request,
                    'No account exists with this Gmail address. Please signup first.'
                )
                raise ImmediateHttpResponse(redirect('login'))

            # Existing normal account: let Allauth authenticate
            # and link it using the verified Google email.

        elif action != 'signup':
            messages.error(
                request,
                'Please start Google authentication from the Login or Signup page.'
            )
            raise ImmediateHttpResponse(redirect('login'))
