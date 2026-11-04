
from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    pass


class UserProfile(models.Model):

    ROLE_CHOICES = (
        ('student', 'Student'),
        ('librarian', 'Librarian'),
    )

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(max_length=10)

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    address = models.TextField()

    # Librarian approval status
    is_approved = models.BooleanField(default=True)

    def __str__(self):
        return self.user.username
