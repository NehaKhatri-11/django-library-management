from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from .models import CustomUser, UserProfile


class SignupForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput,
        required=True
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        required=True
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        required=True
    )

    phone = forms.CharField(
        max_length=10,
        required=True
    )

    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True
    )

    address = forms.CharField(
        widget=forms.Textarea,
        required=True
    )

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'username',
            'email'
        ]

    # Username validation
    def clean_username(self):
        username = self.cleaned_data['username']

        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Username already exists."
            )

        return username

    # Email validation
    def clean_email(self):
        email = self.cleaned_data['email']

        if not email.lower().endswith('@gmail.com'):
            raise forms.ValidationError(
                "Please use a valid Gmail address ending with @gmail.com."
            )

        return email

    # Phone number validation
    def clean_phone(self):
        phone = self.cleaned_data['phone']

        if not phone.isdigit():
            raise forms.ValidationError(
                "Phone number must contain only digits."
            )

        if len(phone) != 10:
            raise forms.ValidationError(
                "Phone number must be exactly 10 digits."
            )

        return phone

    # Password confirmation validation
    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:

            if password != confirm_password:

                self.add_error(
                    'confirm_password',
                    'Password and Confirm Password must be the same.'
                )

        return cleaned_data


# Password Change Form
class CustomPasswordChangeForm(PasswordChangeForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['old_password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter current password'
        })

        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter new password'
        })

        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm new password'
        })