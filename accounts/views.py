from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import views as auth_view
from .models import CustomUser, UserProfile
from books.models import Book, BorrowRecord, Penalty
from .forms import SignupForm
from django.urls import reverse_lazy
from .forms import CustomPasswordChangeForm

# SIGNUP
def signup_view(request):

    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')

        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        role = request.POST.get('role')
        phone = request.POST.get('phone')
        date_of_birth = request.POST.get('date_of_birth')
        address = request.POST.get('address')


        # USERNAME VALIDATION
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request,'accounts/signup.html')

        # EMAIL VALIDATION
        if not email.lower().endswith('@gmail.com'):
            messages.error(request,'Email must end with @gmail.com.')
            return render(request,'accounts/signup.html')

        # PHONE VALIDATION
        if not phone.isdigit():
            messages.error(request,'Phone number must contain only digits.')
            return render(request,'accounts/signup.html')

        if len(phone) != 10:
            messages.error(request,'Phone number must be exactly 10 digits.')
            return render(request,'accounts/signup.html')

        # PASSWORD VALIDATION
        if password != confirm_password:

            messages.error(request,'Password and Confirm Password must be the same.')
            return render(request,'accounts/signup.html')

        # CREATE USER
        user = CustomUser(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email
        )

        user.set_password(password)
        user.save()

        # CREATE PROFILE
        UserProfile.objects.create(
            user=user,
            role=role,
            phone=phone,
            date_of_birth=date_of_birth,
            address=address
        )

        messages.success(request,'Registration successful. Please login.')

        return redirect('login')
    return render(request,'accounts/signup.html')

# LOGIN
def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request,username=username,password=password)

        if user is not None:
            login(request, user)
            profile = UserProfile.objects.get(user=user)

            if profile.role == 'student':
                return redirect('student_dashboard')

            elif profile.role == 'librarian':
                return redirect('librarian_dashboard')

        else:
            messages.error(request,'Invalid username or password.')
            return render(request,'accounts/login.html')
    return render(request, 'accounts/login.html')

# STUDENT DASHBOARD
def student_dashboard(request):

    if not request.user.is_authenticated:
        return redirect('login')

    profile = request.user.userprofile
    borrowed_books_count = BorrowRecord.objects.filter(student=request.user,status='borrowed').count()
    penalties = Penalty.objects.filter(
        borrow_record__student=request.user).order_by('-created_at')

    return render(
        request,'books/student_dashboard.html',
        {
            'profile': profile,
            'borrowed_books_count': borrowed_books_count,
            'penalties': penalties
        }
    )

# LIBRARIAN DASHBOARD
def librarian_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    profile = request.user.userprofile
    total_books = Book.objects.count()

    return render(request,'books/librarian_dashboard.html',{'profile': profile,'total_books': total_books})

# LOGOUT
def custom_logout(request):
    logout(request)
    return redirect('login')

class PasswordResetView(auth_view.PasswordResetView):
    template_name = 'accounts/password_reset.html'

class PasswordResetDoneView(auth_view.PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'

class PasswordResetConfirmView(auth_view.PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'

    def form_valid(self, form):
        form.save()
        return redirect('login')


class PasswordResetCompleteView(auth_view.PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'

class PasswordChangeView(auth_view.PasswordChangeView):
    template_name = 'accounts/password_change.html'
    form_class = CustomPasswordChangeForm
    success_url = reverse_lazy('password_change_done')

class PasswordChangeDoneView(auth_view.PasswordChangeDoneView):
    template_name = 'accounts/password_change_done.html'    
