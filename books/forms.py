from django import forms
from books.models import Category, Author

class BookForm(forms.Form):

    title = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter book title'
        })
    )

    author = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        required=True,
        empty_label='Select Author',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

    isbn = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter ISBN'
        })
    )

    price = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter price'
        })
    )

    published_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        required=True
    )

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=True,
        empty_label='Select Category',
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )

    is_available = forms.BooleanField(
        required=False,
        label='Available',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )

    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Enter book description'
        }),
        required=True
    )

class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category

        fields = ['name', 'description']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category description',
                'rows': 5
            }),
        }

class AuthorForm(forms.Form):

    name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter author name'
        })
    )

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address'
        })
    )

    bio = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Enter author biography'
        }),required=False)    

class PenaltyForm(forms.Form):

    amount_per_day = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=0,
        required=True,
        label='Penalty per Day'
    )

