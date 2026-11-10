
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import views as auth_view
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.urls import reverse_lazy

from .models import CustomUser, UserProfile
from books.models import Book, BorrowRecord, Penalty
from .forms import SignupForm, CustomPasswordChangeForm


# SIGNUP
def signup_view(request):

    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email', '').strip().lower()

        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        role = request.POST.get('role')
        phone = request.POST.get('phone')
        date_of_birth = request.POST.get('date_of_birth')
        address = request.POST.get('address')

        # USERNAME VALIDATION
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/signup.html')

        # EMAIL DUPLICATE VALIDATION
        if CustomUser.objects.filter(email__iexact=email).exists():
            messages.error(
                request,
                'This Gmail address already exists. Please login using your existing account.'
            )
            return render(request, 'accounts/signup.html')

        # EMAIL FORMAT VALIDATION
        if not email.endswith('@gmail.com'):
            messages.error(request, 'Email must end with @gmail.com.')
            return render(request, 'accounts/signup.html')

        # ROLE VALIDATION
        if role not in ['student', 'librarian']:
            messages.error(request, 'Please select a valid role.')
            return render(request, 'accounts/signup.html')

        # PHONE VALIDATION
        if not phone.isdigit():
            messages.error(request, 'Phone number must contain only digits.')
            return render(request, 'accounts/signup.html')

        if len(phone) != 10:
            messages.error(request, 'Phone number must be exactly 10 digits.')
            return render(request, 'accounts/signup.html')

        # PASSWORD VALIDATION
        if password != confirm_password:
            messages.error(
                request,
                'Password and Confirm Password must be the same.'
            )
            return render(request, 'accounts/signup.html')

        # CREATE USER
        user = CustomUser(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email
        )

        user.set_password(password)
        user.save()

        # CREATE STUDENT PROFILE
        if role == 'student':

            UserProfile.objects.create(
                user=user,
                role='student',
                phone=phone,
                date_of_birth=date_of_birth,
                address=address,
                is_approved=True
            )

            messages.success(
                request,
                'Registration successful. Please login.'
            )

            return redirect('login')

        # CREATE LIBRARIAN PROFILE
        elif role == 'librarian':

            UserProfile.objects.create(
                user=user,
                role='librarian',
                phone=phone,
                date_of_birth=date_of_birth,
                address=address,
                is_approved=False
            )

            messages.info(
                request,
                'Your Librarian account is awaiting admin approval.'
            )

            return render(
                request,
                'accounts/librarian_pending.html'
            )

    return render(request, 'accounts/signup.html')


# LOGIN
def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            profile = UserProfile.objects.get(user=user)

            if profile.role == 'student':
                return redirect('student_dashboard')

            elif profile.role == 'librarian':
                return redirect('librarian_dashboard')

        else:
            messages.error(
                request,
                'Invalid username or password.'
            )
            return render(request, 'accounts/login.html')

    return render(request, 'accounts/login.html')


# STUDENT DASHBOARD
def student_dashboard(request):

    if not request.user.is_authenticated:
        return redirect('login')

    profile = request.user.userprofile

    borrowed_books_count = BorrowRecord.objects.filter(
        student=request.user,
        status='borrowed'
    ).count()

    penalties = Penalty.objects.filter(
        borrow_record__student=request.user
    ).order_by('-created_at')

    return render(
        request,
        'books/student_dashboard.html',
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

    # Check whether the user is a Librarian
    if profile.role != 'librarian':
        return redirect('student_dashboard')

    # Check Librarian approval
    if not profile.is_approved:
        messages.info(
            request,
            'Your Librarian account is awaiting admin approval.'
        )
        return render(
            request,
            'accounts/librarian_pending.html'
        )

    total_books = Book.objects.count()

    return render(
        request,
        'books/librarian_dashboard.html',
        {
            'profile': profile,
            'total_books': total_books
        }
    )


# LOGOUT
def custom_logout(request):
    logout(request)
    return redirect('login')


# PASSWORD RESET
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


# PASSWORD CHANGE
class PasswordChangeView(auth_view.PasswordChangeView):
    template_name = 'accounts/password_change.html'
    form_class = CustomPasswordChangeForm
    success_url = reverse_lazy('password_change_done')


class PasswordChangeDoneView(auth_view.PasswordChangeDoneView):
    template_name = 'accounts/password_change_done.html'


# GOOGLE LOGIN REDIRECTING
@login_required
def google_login_redirect(request):

    # Check whether the user already has a profile
    profile = UserProfile.objects.filter(
        user=request.user
    ).first()

    # New Google user: ask them to select a role
    if profile is None:
        return redirect('google_role_selection')

    # Existing Student
    if profile.role == 'student':
        return redirect('student_dashboard')

    # Existing Librarian
    if profile.role == 'librarian':

        if profile.is_approved:
            return redirect('librarian_dashboard')

        messages.info(
            request,
            'Your Librarian account is awaiting admin approval.'
        )

        return render(
            request,
            'accounts/librarian_pending.html'
        )

    return redirect('login')


# GOOGLE ROLE SELECTION
@login_required
def google_role_selection(request):

    # If profile already exists, don't ask for role again
    if UserProfile.objects.filter(user=request.user).exists():
        return redirect('google_login_redirect')

    return render(
        request,
        'accounts/google_role_selection.html'
    )


# GOOGLE ROLE SUBMIT
@login_required
@require_POST
def google_role_submit(request):

    # Prevent creating duplicate profiles
    if UserProfile.objects.filter(user=request.user).exists():
        return redirect('google_login_redirect')

    role = request.POST.get('role')

    if role not in ['student', 'librarian']:
        messages.error(
            request,
            'Please select a valid role.'
        )
        return redirect('google_role_selection')

    # CREATE STUDENT PROFILE
    if role == 'student':

        UserProfile.objects.create(
            user=request.user,
            role='student',
            phone='',
            address='',
            is_approved=True
        )

        messages.success(
            request,
            'Student account created successfully!'
        )

        return redirect('student_dashboard')

    # CREATE LIBRARIAN PROFILE
    if role == 'librarian':

        UserProfile.objects.create(
            user=request.user,
            role='librarian',
            phone='',
            address='',
            is_approved=False
        )

        messages.info(
            request,
            'Your Librarian account is awaiting admin approval.'
        )

        return render(
            request,
            'accounts/librarian_pending.html'
        )

# GOOGLE AUTHENTICATION START
@require_POST
def google_auth_start(request, action):

    if action not in ['login', 'signup']:
        return redirect('login')

    # Remember whether Google authentication started from Login or Signup
    request.session['google_auth_intent'] = action

    return redirect('google_login')
