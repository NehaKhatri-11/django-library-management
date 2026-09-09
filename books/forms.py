from django import forms
from books.models import Book, CATEGORY_CHOICES

class BookForm(forms.Form):
    title = forms.CharField(max_length=200, required=True)
    author = forms.CharField(max_length=100, required=True)
    isbn = forms.CharField(max_length=20, required=True)
    price = forms.DecimalField(max_digits=8, decimal_places=2, required=True)
    published_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True)
    category = forms.ChoiceField(choices=CATEGORY_CHOICES, required=True)
    is_available = forms.BooleanField(required=False, label='Available')
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'cols': 50}), required=True)

# from django import forms
# from books.models import Book

# class BookForm(forms.ModelForm):
#     class Meta:
#         model = Book
#         exclude = ['created_by', 'created_at']