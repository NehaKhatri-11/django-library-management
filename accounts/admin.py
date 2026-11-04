
from django.contrib import admin
from .models import CustomUser, UserProfile


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name')
    search_fields = ('username', 'email')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'role',
        'phone',
        'is_approved',
    )

    list_filter = (
        'role',
        'is_approved',
    )

    search_fields = (
        'user__username',
        'user__email',
    )

    list_editable = ('is_approved',)

    actions = ['approve_librarians']

    @admin.action(description='Approve selected Librarian accounts')
    def approve_librarians(self, request, queryset):

        updated = queryset.filter(
            role='librarian'
        ).update(is_approved=True)

        self.message_user(
            request,
            f'{updated} Librarian account(s) approved successfully.'
        )
