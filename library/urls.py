from django.urls import path
from . import views
urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("books/", views.books, name="books"),
    path("books/add/", views.book_add, name="book_add"),
    path("books/<int:pk>/edit/", views.book_edit, name="book_edit"),
    path("books/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("books/<int:pk>/reserve/", views.reserve, name="reserve"),
    path("issue/<int:pk>/", views.issue, name="issue"),
    path("transactions/", views.transactions, name="transactions"),
    path("transactions/<int:pk>/return/", views.return_book, name="return_book"),
    path("reservations/", views.reservations, name="reservations"),
]
