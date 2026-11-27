from datetime import timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.http import HttpResponseForbidden
from .models import Book, Category, Transaction, Reservation, Profile, Notice
from .forms import RegisterForm, BookForm

def role(user):
    return getattr(getattr(user, "profile", None), "role", "STUDENT")
def staff(user): return user.is_superuser or role(user) in ("LIBRARIAN","ADMIN")
def home(request):
    if request.user.is_authenticated: return redirect("dashboard")
    return render(request,"library/home.html",{"book_count":Book.objects.count(),"available":sum(b.available_count() for b in Book.objects.all())})
def register(request):
    if request.method == "POST":
        form=RegisterForm(request.POST)
        if form.is_valid():
            user=form.save(); login(request,user); messages.success(request,"Your account is ready.")
            return redirect("dashboard")
    else: form=RegisterForm()
    return render(request,"library/register.html",{"form":form})
@login_required
def dashboard(request):
    books=Book.objects.all()
    tx=Transaction.objects.filter(member=request.user) if not staff(request.user) else Transaction.objects.all()
    context={"total_books":books.count(),"available":sum(b.available_count() for b in books),"issued":Transaction.objects.filter(status="ISSUED").count(),"overdue":Transaction.objects.filter(status="ISSUED",due_date__lt=timezone.localdate()).count(),"members":Profile.objects.count(),"fines":Transaction.objects.aggregate(v=Sum("fine"))["v"] or 0,"recent":tx.select_related("book","member").order_by("-issued_at")[:8],"popular":books.annotate(borrows=Count("transactions")).order_by("-borrows")[:5],"is_staff":staff(request.user),"notices":Notice.objects.filter(user=request.user).order_by("-created_at")[:5]}
    return render(request,"library/dashboard.html",context)
@login_required
def books(request):
    qs=Book.objects.select_related("category").all()
    q=request.GET.get("q","").strip(); cat=request.GET.get("category","")
    if q: qs=qs.filter(Q(title__icontains=q)|Q(author__icontains=q)|Q(isbn__icontains=q))
    if cat: qs=qs.filter(category_id=cat)
    return render(request,"library/books.html",{"books":qs,"categories":Category.objects.all(),"q":q,"selected":cat,"is_staff":staff(request.user)})
@login_required
def book_add(request):
    if not staff(request.user): return HttpResponseForbidden()
    form=BookForm(request.POST or None)
    if form.is_valid(): form.save(); messages.success(request,"Book added."); return redirect("books")
    return render(request,"library/book_form.html",{"form":form,"heading":"Add a book"})
@login_required
def book_edit(request,pk):
    if not staff(request.user): return HttpResponseForbidden()
    obj=get_object_or_404(Book,pk=pk); form=BookForm(request.POST or None,instance=obj)
    if form.is_valid(): form.save(); messages.success(request,"Book updated."); return redirect("books")
    return render(request,"library/book_form.html",{"form":form,"heading":"Edit book"})
@login_required
def book_delete(request,pk):
    if not staff(request.user): return HttpResponseForbidden()
    if request.method=="POST": get_object_or_404(Book,pk=pk).delete(); messages.success(request,"Book deleted.")
    return redirect("books")
@login_required
def issue(request,pk):
    book=get_object_or_404(Book,pk=pk)
    if request.method=="POST":
        if book.available_count()>0 and not Transaction.objects.filter(member=request.user,status="ISSUED").count()>=3:
            Transaction.objects.create(member=request.user,book=book,due_date=timezone.localdate()+timedelta(days=14),librarian=request.user if staff(request.user) else None)
            messages.success(request,f"'{book.title}' issued. Due in 14 days.")
        else: messages.error(request,"No copies available or your 3-book borrowing limit is reached.")
    return redirect("books")
@login_required
def reserve(request,pk):
    book=get_object_or_404(Book,pk=pk)
    if request.method=="POST":
        Reservation.objects.get_or_create(member=request.user,book=book,status="WAITING")
        messages.success(request,"Reservation placed.")
    return redirect("books")
@login_required
def transactions(request):
    qs=Transaction.objects.select_related("member","book").order_by("-issued_at")
    if not staff(request.user): qs=qs.filter(member=request.user)
    return render(request,"library/transactions.html",{"transactions":qs,"is_staff":staff(request.user)})
@login_required
def return_book(request,pk):
    tx=get_object_or_404(Transaction,pk=pk)
    if not staff(request.user) and tx.member_id!=request.user.id: return HttpResponseForbidden()
    if request.method=="POST" and tx.status=="ISSUED":
        tx.returned_at=timezone.localdate(); tx.fine=Decimal(max(0,(tx.returned_at-tx.due_date).days))*Decimal("10.00"); tx.status="RETURNED"; tx.librarian=request.user if staff(request.user) else None; tx.save()
        messages.success(request,f"Book returned. Fine: ₹{tx.fine}")
    return redirect("transactions")
@login_required
def reservations(request):
    qs=Reservation.objects.select_related("member","book").order_by("-created_at")
    if not staff(request.user): qs=qs.filter(member=request.user)
    return render(request,"library/reservations.html",{"reservations":qs})
