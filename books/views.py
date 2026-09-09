from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Book
from .forms import BookForm


# READ: Book List & Dashboard
def book_list(request):
    queryset = Book.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '')
    if search_query:
        queryset = queryset.filter(title__icontains=search_query)

    # Filter by Category
    category_query = request.GET.get('category', '')
    if category_query:
        queryset = queryset.filter(category=category_query)

    # Filter by Availability
    available_only = request.GET.get('available', '')
    if available_only == 'true':
        queryset = queryset.filter(is_available=True)

    # Dashboard Statistics
    stats = {
        'total': Book.objects.count(),
        'available': Book.objects.filter(is_available=True).count(),
        'borrowed': Book.objects.filter(is_available=False).count(),
    }

    context = {
        'books': queryset,
        'categories': Book.CATEGORY_CHOICES,
        'stats': stats,
        'search_query': search_query,
    }

    return render(request, 'books/book_list.html', context)


# READ: Detail View
def book_detail(request, id):
    book = get_object_or_404(Book, id=id)

    return render(
        request,
        'books/book_detail.html',
        {'book': book}
    )


# CREATE: Add Book
def book_create(request):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    if request.method == 'POST':
        form = BookForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            Book.objects.create(
                title=data.get('title'),
                author=data.get('author'),
                isbn=data.get('isbn'),
                price=data.get('price'),
                published_date=data.get('published_date'),
                category=data.get('category'),
                is_available=data.get('is_available'),
                description=data.get('description'),
                created_by=request.user
            )

            messages.success(request, "Book added successfully!")
            return redirect('book_list')

    else:
        form = BookForm()

    context = {
        'form': form,
        'title': 'Add Book',
    }

    return render(request, 'books/book_form.html', context)


# UPDATE: Edit Book
def book_update(request, id):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        form = BookForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            book.title = data.get('title')
            book.author = data.get('author')
            book.isbn = data.get('isbn')
            book.price = data.get('price')
            book.published_date = data.get('published_date')
            book.category = data.get('category')
            book.is_available = data.get('is_available')
            book.description = data.get('description')

            book.save()

            messages.success(request, "Book updated successfully!")
            return redirect('book_list')

    else:
        form = BookForm(initial={
            'title': book.title,
            'author': book.author,
            'isbn': book.isbn,
            'price': book.price,
            'published_date': book.published_date,
            'category': book.category,
            'is_available': book.is_available,
            'description': book.description
        })

    context = {
        'form': form,
        'book': book,
    }

    return render(request, 'books/book_update.html', context)


# DELETE: Delete Book
def book_delete(request, id):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        book.delete()

        messages.success(request, "Book deleted successfully!")
        return redirect('book_list')

    return render(
        request,
        'books/book_confirm_delete.html',{'book': book}
    )