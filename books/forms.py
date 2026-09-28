from django import forms
from books.models import Book, Category, Author, Penalty

class BookForm(forms.Form):
    title = forms.CharField(max_length=200, required=True)
    author = forms.ModelChoiceField(queryset=Author.objects.all(),required=True)
    isbn = forms.CharField(max_length=20, required=True)
    price = forms.DecimalField(max_digits=8, decimal_places=2, required=True)
    published_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True)
    category = forms.ModelChoiceField(queryset=Category.objects.all(),required=True)
    is_available = forms.BooleanField(required=False, label='Available')
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'cols': 50}), required=True)

class CategoryForm(forms.Form):
    name = forms.CharField(max_length=100,required=True)
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'cols': 50}),
        required=False
    )

class AuthorForm(forms.Form):

    name = forms.CharField(max_length=100,required=True)
    email = forms.EmailField(required=True)
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 5,'placeholder': 'Enter author biography'}),required=False)    

class PenaltyForm(forms.Form):

    amount_per_day = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=0,
        required=True,
        label='Penalty per Day'
    )

