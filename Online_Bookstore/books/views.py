import json
from datetime import timedelta
from functools import wraps

from django.contrib.auth import authenticate, login
from django.db import transaction
from django.db.models import Sum, F, DecimalField, Q, Count
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt

from .models import Book, WritesBook, Customer, Order, OrderItem

from torch.ao.nn.quantized.functional import threshold

from .models import Book,User,WritesBook,Customer,Order,OrderItem
# Create your views here.


from functools import wraps
from django.http import JsonResponse

def admin_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=401)
        if request.user.role != "Admin":
            return JsonResponse({"error": "Access denied"}, status=403)
        return view_func(request, *args, **kwargs)
    return wrapper


@csrf_exempt
def login_user(request):
    data = json.loads(request.body)
    user = authenticate(request, username=data.get("email"), password=data.get("password"))
    if user is None:
        return JsonResponse({"error": "Invalid email or password"}, status=401)
    login(request, user)
    return JsonResponse({"message": "Login successful", "role": user.role,"username": user.username})

#Search functionalities
def get_books(request):
    books = Book.objects.all()
    return JsonResponse({'books':list(books)})

def get_book_by_isbn(request,book_id):
    book = get_object_or_404(Book, pk=book_id)
    return JsonResponse({'book':book})

def get_book_by_title(request):
    word = request.GET.get('title', '')
    books = Book.objects.filter(Title__icontains=word)
    return JsonResponse({'books':books})

def get_book_by_category(request):
    category = request.GET.get('category', '')
    books = Book.objects.filter(Category__icontains=category)
    return JsonResponse({'books':books})

def get_book_by_author(request):
    author = request.GET.get('author', '')
    books = Book.objects.filter(Author__icontains=author)
    return JsonResponse({'books':books})

def get_book_by_publisher(request):
    publisher = request.GET.get('publisher', '')
    books = Book.objects.filter(Publisher__icontains=publisher)
    return JsonResponse({'books':books})
@csrf_exempt
@admin_only
def add_book(request):
    data = json.loads(request.body)
    ISBN = data.get("ISBN")
    Title = data.get("Title")
    Author = data.get("Author")
    Publisher = data.get("Publisher")
    quantity = int(data.get("quantity"))
    threshold = data.get("threshold")
    price = data.get("price")
    publication_year = data.get("publication_year")
    category = data.get("category")

    book = Book.objects.create(
        ISBN=ISBN,
        Title = Title,
        Author = Author,
        Publisher = Publisher,
        quantity = quantity,
        threshold = threshold,
        price = price,
        publication_year = publication_year,
        category = category,
    )
    if Book.objects.filter(ISBN=book.ISBN).exists():
        return JsonResponse({
            "success": True,
            "message": "Book added successfully",
            "ISBN": book.ISBN
        }, status=201)

    else:
        return JsonResponse({
            "success": False,
            "message": "Failed to add book"
        }, status=500)
@csrf_exempt
@admin_only
def modify_book(request,isbn):
    book = get_object_or_404(Book, ISBN=isbn)
    data = json.loads(request.body)

    book.Stock = data.get("Stock", book.Stock)
    book.save()

    return JsonResponse({
        "success": True,
        "message": "Book updated successfully",
        "ISBN": book.ISBN,
        "Stock": book.Stock
    })

@csrf_exempt
@admin_only
def confirm_order(request,order_id):
    order = get_object_or_404(Order, pk=order_id)
    order.Status = Order.Status.CONFIRMED
    order.save()
    return JsonResponse({"success": True, "message": "Order confirmed"})
@csrf_exempt
@admin_only
def total_sales(request):
    start_date = parse_date(request.GET.get("start_date"))
    end_date = parse_date(request.GET.get("end_date"))
    sales = Order.objects.filter(
        OrderType="Customer",
        Status="Confirmed",
        OrderDate__date__range=(start_date, end_date)
    )
    total_books = sales.aggregate(total=Coalesce(Sum("OrderItem__Quantity"), 0))["total"]
    total_price = sales.aggregate(total=Coalesce(Sum(F("OrderItem__Quantity") * F("OrderItem__ISBN__Price"),output_field=DecimalField()),0))["total"]

    return JsonResponse({
        "total_books_sold": total_books,
        "total_sales": total_price
    })
@csrf_exempt
@admin_only
def top_5_customers(request):
    start_date = timezone.now() - timedelta(days=90)
    end_date = timezone.now()

    customers = Customer.objects.annotate(total_purchase=Sum("Orders__price",
                    filter=(Q(Orders__OrderType='Customer'),
                            Q(Orders__Status='Confirmed'),
                            Q(Orders__OrderDate__range=(start_date, end_date)))
                                                             )).filter(total_purchase__isnull=False).order_by('-total_purchase')[:5]

    data = [
        {
            "customer_id": customer.UserID,
            "total_purchase": customer.total_purchase
        }
        for customer in customers
    ]

    return JsonResponse(data, safe=False)
@csrf_exempt
@admin_only
def top_3_selling_books(request):
    category = request.GET.get("category")
    books = Book.objects.filter(category=category).annotate(total=Sum("OrderItem__Quantity",filter=Q(
                orderitem__OrderID__OrderType="Customer",
                orderitem__OrderID__Status="Confirmed"
            ))).filter(total__gt=0).order_by('-total')[:3]

    data = [
        {
            "ISBN": book.ISBN,
            "Title": book.Title,
            "total_sold": book.total_sold
        }
        for book in books
    ]

    return JsonResponse(data, safe=False)

@csrf_exempt
@admin_only
def total_num_of_orders(request,isbn):
    count = OrderItem.objects.filter(
        ISBN=isbn,
        OrderID__OrderType="Publisher"
    ).aggregate(
        total=Count("OrderID", distinct=True)
    )["total"]

    return JsonResponse({
        "ISBN": isbn,
        "times_ordered": count
    })
@csrf_exempt
@admin_only
def pending_orders(request):
    orders = OrderItem.objects.filter(
        OrderID__OrderType="Publisher",
        OrderID__Status="Pending"
    ).values(
        "OrderID__OrderID",
        "ISBN",
        "Quantity",
        "OrderID__OrderDate"
    ).order_by(
        "OrderID__OrderDate"
    )

    data = [
        {
            "OrderID": item["OrderID__OrderID"],
            "ISBN": item["ISBN"],
            "Quantity": item["Quantity"],
            "OrderDate": item["OrderID__OrderDate"]
        }
        for item in orders
    ]

    return JsonResponse(data, safe=False)

