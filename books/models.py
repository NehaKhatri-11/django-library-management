from django.db import models
from django.contrib.auth.models import User

# Create your models here.
CATEGORY_CHOICES = [
    ('Programming', 'Programming'),
    ('Fiction', 'Fiction'),
    ('Science', 'Science'),
    ('History', 'History'),
    ('Business', 'Business'),
]

class Book(models.Model):
    CATEGORY_CHOICES = [
    ('Programming', 'Programming'),
    ('Fiction', 'Fiction'),
    ('Science', 'Science'),
    ('History', 'History'),
    ('Business', 'Business'),
]

    title = models.CharField(max_length=200) 
    author = models.CharField(max_length=100) 
    isbn = models.CharField(max_length=20, unique=True) 
    price = models.DecimalField(max_digits=8, decimal_places=2) 
    published_date = models.DateField(auto_now_add=True) 
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES) 
    is_available = models.BooleanField(default=True) 
    description = models.TextField() 
    created_at = models.DateTimeField(auto_now_add=True) 
    
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')

    def __str__(self):
        return self.title