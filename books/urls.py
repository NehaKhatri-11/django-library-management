from django.urls import path
from . import views

urlpatterns = [
    #Category
    path('', views.book_list, name='book_list'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_add, name='category_add'),
    path('categories/<int:id>/edit/',views.category_edit,name='category_edit'),
    path('categories/<int:id>/delete/',views.category_delete,name='category_delete'),
    #book
    path('add/', views.book_create, name='book_add'),
    path('<int:id>/', views.book_detail, name='book_detail'),
    path('<int:id>/edit/', views.book_update, name='book_edit'),
    path('<int:id>/delete/', views.book_delete, name='book_delete'),
    #author
    path('authors/', views.author_list, name='author_list'),
    path('authors/add/', views.author_add, name='author_add'),
    path('authors/<int:id>/edit/', views.author_edit, name='author_edit'),
    path('authors/<int:id>/delete/', views.author_delete, name='author_delete'),
    #borrow
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('student-borrowings/', views.student_borrowings, name='student_borrowings'),
    path('borrowings/', views.borrowings, name='borrowings'),
    path('borrowings/<int:id>/return/', views.return_book, name='return_book'),
    path('overdue/',views.overdue_books,name='overdue_books'),
    #penalty
    path('borrowings/<int:borrow_id>/penalty/add/',views.add_penalty,name='add_penalty'),
    path('borrowings/<int:borrow_id>/penalty/add/',views.add_penalty,name='add_penalty'),
    path('penalties/',views.penalty_list,name='penalty_list'),
    path('penalties/<int:penalty_id>/paid/',views.mark_penalty_paid,name='mark_penalty_paid'),
    
]
