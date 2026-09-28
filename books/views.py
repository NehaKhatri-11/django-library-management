from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import *
from .forms import *
from django.utils import timezone
from datetime import timedelta


# READ: Book List & Dashboard
def book_list(request):
    queryset = Book.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '')
    if search_query:
        title_books = queryset.filter(title__icontains=search_query)
        author_books = queryset.filter(author__name__icontains=search_query)

        queryset = (title_books|author_books)

    # Filter by Category
    category_query = request.GET.get('category', '')
    if category_query:
        queryset = queryset.filter(category_id=category_query)

    # Filter by Availability
    available = request.GET.get('available', '')

    if available == 'true':
        queryset = queryset.filter(is_available=True)

    elif available == 'borrowed':
        queryset = queryset.filter(is_available=False)

    elif available == 'overdue':
        queryset = queryset.filter(
            is_available=False,
            borrowrecord__status='borrowed',
            borrowrecord__due_date__lt=timezone.now().date()
            ).distinct()

    # Dashboard Statistics
    stats = {
        'total': Book.objects.count(),
        'available': Book.objects.filter(is_available=True).count(),
        'borrowed': Book.objects.filter(is_available=False).count(),
    }

    context = {
        'books': queryset,
        'categories': Category.objects.all(),
        'stats': stats,
        'search_query': search_query,
    }

    return render(request, 'books/book_list.html', context)


# READ: Detail View
def book_detail(request, id):

    book = get_object_or_404(Book, id=id)

    # Get the current active borrowing record
    borrow_record = BorrowRecord.objects.filter(book=book,status='borrowed').first()

    return render(request,'books/book_detail.html',{'book': book,'borrow_record': borrow_record})


# CREATE: Add Book
def book_create(request):
    if not request.user.is_authenticated:
        return redirect('admin:login')

    if request.method == 'POST':
        form = BookForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            book = Book.objects.create(
                title=data.get('title'),
                isbn=data.get('isbn'),
                price=data.get('price'),
                published_date=data.get('published_date'),
                category=data.get('category'),
                is_available=data.get('is_available'),
                description=data.get('description'),
                created_by=request.user
            )

            book.author.add(data.get('author'))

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
            book.isbn = data.get('isbn')
            book.price = data.get('price')
            book.published_date = data.get('published_date')
            book.category = data.get('category')
            book.is_available = data.get('is_available')
            book.description = data.get('description')

            book.save()

            book.author.set([data.get('author')])

            messages.success(request, "Book updated successfully!")
            return redirect('book_list')

    else:
        form = BookForm(initial={
            'title': book.title,
            'author': book.author.all(),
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

    return render(request,'books/book_confirm_delete.html',{'book': book})

# Category list
def category_list(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage categories.')
        return redirect('book_list')

    categories = Category.objects.all().order_by('name')

    return render(request,'books/category_list.html',{'categories': categories})

# Category Add
def category_add(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage categories.')
        return redirect('book_list')

    if request.method == 'POST':
        form = CategoryForm(request.POST)

        if form.is_valid():
            Category.objects.create(
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description']
            )

            messages.success(request,'Category added successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request,'books/category_form.html',
        {'form': form,'title': 'Add Category'})

# Category Edit
def category_edit(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage categories.')
        return redirect('book_list')

    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        form = CategoryForm(request.POST)

        if form.is_valid():
            category.name = form.cleaned_data['name']
            category.description = form.cleaned_data['description']
            category.save()
            messages.success(request,'Category updated successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm(
            initial={
                'name': category.name,
                'description': category.description
            }
        )

    return render(request,'books/category_form.html',
        {
            'form': form,
            'category': category,
            'title': 'Edit Category'
        }
    )

# Category Delete
def category_delete(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage categories.')
        return redirect('book_list')

    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        category.delete()
        messages.success(request,'Category deleted successfully!')
        return redirect('category_list')
    return render(request,'books/category_confirm_delete.html',{'category': category})

def author_list(request):

    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage authors.')
        return redirect('book_list')

    authors = Author.objects.all().order_by('name')

    return render(request,'books/author_list.html',
        {
            'authors': authors
        }
    )

# Author Add
def author_add(request):

    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage authors.')
        return redirect('book_list')

    if request.method == 'POST':
        form = AuthorForm(request.POST)

        if form.is_valid():

            Author.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                bio=form.cleaned_data['bio']
            )

            messages.success(request, 'Author added successfully!')
            return redirect('author_list')

    else:
        form = AuthorForm()

    return render(request,'books/author_form.html',
        {
            'form': form,
            'title': 'Add Author'
        }
    )

# Author Edit
def author_edit(request, id):

    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage authors.')
        return redirect('book_list')

    author = get_object_or_404(Author, id=id)

    if request.method == 'POST':
        form = AuthorForm(request.POST)

        if form.is_valid():

            author.name = form.cleaned_data['name']
            author.email = form.cleaned_data['email']
            author.bio = form.cleaned_data['bio']
            author.save()
            messages.success(request, 'Author updated successfully!')
            return redirect('author_list')

    else:

        form = AuthorForm(
            initial={
                'name': author.name,
                'email': author.email,
                'bio': author.bio
            }
        )

    return render(request,'books/author_form.html',
        {
            'form': form,
            'author': author,
            'title': 'Edit Author'
        }
    )

# Author Delete
def author_delete(request, id):

    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'librarian':
        messages.error(request, 'Only librarians can manage authors.')
        return redirect('book_list')

    author = get_object_or_404(Author, id=id)
    if request.method == 'POST':
        author.delete()
        messages.success(request, 'Author deleted successfully!')
        return redirect('author_list')
    return render(request,'books/author_confirm_delete.html',{'author': author})

# borrowing book
def borrow_book(request, book_id):
    # Only logged-in users can borrow
    if not request.user.is_authenticated:
        return redirect('login')

    # Only students can borrow
    if request.user.userprofile.role != 'student':
        messages.error(request, 'Only students can borrow books.')
        return redirect('book_list')

    book = get_object_or_404(Book, id=book_id)

    # Cannot borrow unavailable book
    if not book.is_available:
        messages.error(request, 'This book is currently unavailable.')
        return redirect('book_detail', id=book.id)

    # Borrowing period = 14 days
    due_date = timezone.now().date() + timedelta(days=14)

    # Create borrowing record
    BorrowRecord.objects.create(
        student=request.user,
        book=book,
        due_date=due_date,
        status='borrowed'
    )

    # Make book unavailable
    book.is_available = False
    book.save()

    messages.success(request, 'Book borrowed successfully!')
    return redirect('student_borrowings')

# student borrowing view
def student_borrowings(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.userprofile.role != 'student':
        messages.error(request, 'Only students can view their borrowings.')
        return redirect('book_list')

    records = BorrowRecord.objects.filter(
        student=request.user
    ).order_by('-borrowed_at')

    today = timezone.now().date()

    return render(
        request,
        'books/student_borrowing.html',
        {
            'records': records,
            'today': today
        }
    )

# librarian borrowing view
def borrowings(request):

    # User must be logged in
    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarians can see borrowing records
    if request.user.userprofile.role != 'librarian':
        messages.error(request,'Only librarians can view all borrowings.')
        return redirect('book_list')

    # Show only currently borrowed books
    records = BorrowRecord.objects.filter(status='borrowed').order_by('-borrowed_at')

    return render(request,'books/borrowing.html',{'records': records})

# return book view
def return_book(request, id):

    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarian can return
    if request.user.userprofile.role != 'librarian':
        return redirect('book_list')

    record = get_object_or_404(BorrowRecord,id=id)

    # Show confirmation page
    if request.method == 'GET':

        return render(request,'books/confirm_return.html',{'record': record})

    # Confirm return
    if request.method == 'POST':

        record.status = 'returned'
        record.returned_at = timezone.now()
        record.save()

        # Make book available
        record.book.is_available = True
        record.book.save()

        # Go back to book list
        return redirect('book_list')

# book OverDue date
def overdue_books(request):

    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarian can see overdue books

    if request.user.userprofile.role != 'librarian':
        return redirect('book_list')

    today = timezone.now().date()
    records = BorrowRecord.objects.filter(status='borrowed',due_date__lt=today,returned_at__isnull=True).order_by('due_date')

    for record in records:
        record.overdue_days = (today - record.due_date).days
    return render(request,'books/overdue_books.html',{'records': records,'today': today})

# add penalty
def add_penalty(request, borrow_id):

    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarian can add penalty
    if request.user.userprofile.role != 'librarian':
        return redirect('book_list')

    record = get_object_or_404(BorrowRecord,id=borrow_id)

    # Borrowing must still be active
    if record.status != 'borrowed':
        messages.error(request,'This borrowing has already been returned.')
        return redirect('overdue_books')

    # Check whether book is actually overdue
    today = timezone.now().date()

    if record.due_date >= today:
        messages.error(request,'This book is not overdue.')
        return redirect('overdue_books')

    # Prevent second penalty
    if hasattr(record, 'penalty'):
        messages.error(request,'A penalty already exists for this borrowing.')
        return redirect('overdue_books')

    # Calculate overdue days
    overdue_days = (today - record.due_date).days
    if request.method == 'POST':
        form = PenaltyForm(request.POST)
        if form.is_valid():
            amount_per_day = form.cleaned_data[
                'amount_per_day'
            ]
            total_amount = overdue_days * amount_per_day
            Penalty.objects.create(
                borrow_record=record,
                overdue_days=overdue_days,
                amount_per_day=amount_per_day,
                total_amount=total_amount
            )

            messages.success(request,'Penalty added successfully.')
            return redirect('overdue_books')

    else:
        form = PenaltyForm()
    return render(request,'books/add_penalty.html',{'record': record,'form': form,'overdue_days': overdue_days})

# penalty list
def penalty_list(request):

    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarian can view penalties
    if request.user.userprofile.role != 'librarian':
        return redirect('book_list')

    penalties = Penalty.objects.all().order_by('-created_at')
    return render(request,'books/penalty_list.html',{'penalties': penalties})

#mark panalty paid
def mark_penalty_paid(request, penalty_id):

    if not request.user.is_authenticated:
        return redirect('login')

    # Only librarian can mark penalty as paid

    if request.user.userprofile.role != 'librarian':
        return redirect('book_list')

    # Only allow POST request

    if request.method != 'POST':
        return redirect('penalty_list')

    penalty = get_object_or_404(
        Penalty,
        id=penalty_id
    )

    # If already paid, keep it paid

    if penalty.paid:
        messages.error(request,'This penalty is already paid.')
        return redirect('penalty_list')

    # Mark penalty as paid

    penalty.paid = True
    penalty.save()

    messages.success(request,'Penalty marked as paid successfully.')
    return redirect('penalty_list')
