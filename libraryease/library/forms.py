from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Book, Category, Profile

class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    role = forms.ChoiceField(choices=[("STUDENT","Student"),("FACULTY","Faculty")])
    member_id = forms.CharField(max_length=40, required=False)
    department = forms.CharField(max_length=80, required=False)
    phone = forms.CharField(max_length=20, required=False)
    class Meta:
        model = User
        fields = ["username","first_name","last_name","email","password1","password2"]
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            Profile.objects.create(user=user, role=self.cleaned_data["role"], member_id=self.cleaned_data["member_id"], department=self.cleaned_data["department"], phone=self.cleaned_data["phone"])
        return user

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title","isbn","author","publisher","category","edition","publication_year","language","quantity","shelf_location","description"]
        widgets = {"description": forms.Textarea(attrs={"rows":3})}
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name","description"]
