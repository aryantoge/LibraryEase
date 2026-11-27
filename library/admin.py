from django.contrib import admin
from .models import Profile, Category, Book, Transaction, Reservation, Notice
admin.site.register([Profile, Category, Book, Transaction, Reservation, Notice])
