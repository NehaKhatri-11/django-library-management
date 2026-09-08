from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('<int:id>/', views.book_detail, name='book_detail'),
    path('add/', views.book_create, name='book_add'),
    path('<int:id>/edit/', views.book_update, name='book_edit'),
    path('<int:id>/delete/', views.book_delete, name='book_delete'),
]