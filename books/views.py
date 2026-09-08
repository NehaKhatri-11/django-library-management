from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Book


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
    return render(request, 'books/book_detail.html', {'book': book})


# CREATE: Add Book
def book_create(request):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    if request.method == 'POST':
        Book.objects.create(
            title=request.POST.get('title'),
            author=request.POST.get('author'),
            isbn=request.POST.get('isbn'),
            price=request.POST.get('price'),
            published_date=request.POST.get('published_date'),
            category=request.POST.get('category'),
            is_available=request.POST.get('is_available') == 'on',
            description=request.POST.get('description'),
            created_by=request.user
        )
        messages.success(request, "Book added successfully!")
        return redirect('book_list')

    context = {
        'categories': Book.CATEGORY_CHOICES,
        'title': 'Add Book'
    }
    return render(request, 'books/book_form.html', context)


# UPDATE: Edit Book
def book_update(request, id):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.isbn = request.POST.get('isbn')
        book.price = request.POST.get('price')
        book.published_date = request.POST.get('published_date')
        book.category = request.POST.get('category')
        book.is_available = request.POST.get('is_available') == 'on'
        book.description = request.POST.get('description')
        book.save()

        messages.success(request, "Book updated successfully!")
        return redirect('book_list')

    context = {
        'book': book,
        'categories': Book.CATEGORY_CHOICES,
        'title': 'Edit Book'
    }
    return render(request, 'books/book_form.html', context)


# DELETE: Delete Book
def book_delete(request, id):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        book.delete()
        messages.success(request, "Book deleted successfully!")
        return redirect('book_list')

    return render(request, 'books/book_confirm_delete.html', {'book': book})