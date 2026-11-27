from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Profile(models.Model):
    ROLE_CHOICES = [("STUDENT","Student"),("FACULTY","Faculty"),("LIBRARIAN","Librarian"),("ADMIN","Administrator")]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default="STUDENT")
    member_id = models.CharField(max_length=40, blank=True)
    department = models.CharField(max_length=80, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    def __str__(self): return f"{self.user.username} ({self.role})"

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    def __str__(self): return self.name

class Book(models.Model):
    title = models.CharField(max_length=180)
    isbn = models.CharField(max_length=30, blank=True)
    author = models.CharField(max_length=120)
    publisher = models.CharField(max_length=120, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    edition = models.CharField(max_length=40, blank=True)
    publication_year = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=40, default="English")
    quantity = models.PositiveIntegerField(default=1)
    shelf_location = models.CharField(max_length=40, blank=True)
    description = models.TextField(blank=True)
    def issued_count(self): return self.transactions.filter(status="ISSUED").count()
    def available_count(self): return max(0, self.quantity - self.issued_count())
    def __str__(self): return self.title

class Transaction(models.Model):
    STATUS = [("ISSUED","Issued"),("RETURNED","Returned"),("OVERDUE","Overdue"),("LOST","Lost")]
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name="library_transactions")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="transactions")
    issued_at = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    returned_at = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="ISSUED")
    fine = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    remarks = models.TextField(blank=True)
    librarian = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="processed_transactions")
    def save(self, *args, **kwargs):
        if not self.due_date: self.due_date = self.issued_at + timedelta(days=14)
        super().save(*args, **kwargs)
    @property
    def late_days(self):
        end = self.returned_at or timezone.localdate()
        return max(0, (end - self.due_date).days)
    def __str__(self): return f"{self.book} — {self.member}"

class Reservation(models.Model):
    STATUS = [("WAITING","Waiting"),("READY","Ready"),("CANCELLED","Cancelled"),("FULFILLED","Fulfilled")]
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=STATUS, default="WAITING")

class Notice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.CharField(max_length=240)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
