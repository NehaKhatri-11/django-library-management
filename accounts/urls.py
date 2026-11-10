
from django.urls import path

from .views import (
    signup_view,
    login_view,
    student_dashboard,
    librarian_dashboard,
    custom_logout,
    google_login_redirect,
    google_role_selection,
    google_role_submit,
    google_auth_start,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
    PasswordChangeView,
    PasswordChangeDoneView,
)

urlpatterns = [

    # Signup
    path('signup/', signup_view, name='signup'),
    # Login
    path('login/', login_view, name='login'),
    # Logout
    path('logout/', custom_logout, name='logout'),
    # Student Dashboard
    path('student-dashboard/', student_dashboard, name='student_dashboard'),
    # Librarian Dashboard
    path('librarian-dashboard/', librarian_dashboard, name='librarian_dashboard'),
    # Forgot Password
    path('password-reset/', PasswordResetView.as_view(), name='password_reset'),
    # Password Reset Done
    path('password-reset/done/', PasswordResetDoneView.as_view(), name='password_reset_done'),
    # Password Reset Confirm
    path('password-reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    # Password Reset Complete
    path('password-reset/complete/', PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    # Password Change
    path('password-change/', PasswordChangeView.as_view(), name='password_change'),
    # Password Change Done
    path('password-change/done/', PasswordChangeDoneView.as_view(), name='password_change_done'),
    # Google Login Redirect
    path('google-redirect/', google_login_redirect, name='google_login_redirect'),
    # Google Role Selection
    path('google-role-selection/', google_role_selection, name='google_role_selection'),
    # Google Role Submit
    path('google-role-submit/', google_role_submit, name='google_role_submit'),
    # Google Authentication Start
    path('google-auth-start/<str:action>/',google_auth_start,name='google_auth_start'),

]
