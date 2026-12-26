import json
from datetime import timedelta
from functools import wraps

from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db import transaction
from django.db.models import Sum, F, DecimalField, Q, Count, ExpressionWrapper
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404
import json
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import logout
from django.db.models import Prefetch
from django.db import transaction, IntegrityError
from ..models import (
    Book, WritesBook, Customer, Order, OrderItem,
    PublisherOrder, CustomerOrder, User, ShoppingCart,
    CartItem, CreditCard,Publisher, Author
)
from django.db.models import Sum,Q
from decimal import Decimal
from django.utils import timezone
from datetime import datetime
from collections import defaultdict
from django.contrib.auth import logout, update_session_auth_hash
#from torch.ao.nn.quantized.functional import threshold
# Create your views here.

from django.shortcuts import render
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
@admin_only
def get_count(request):
    books = Book.objects.count()
    customer = Customer.objects.count()
    pending = PublisherOrder.objects.filter(Status="Pending").count()
    sales = CustomerOrder.objects.filter(
        Status="Confirmed",
    )
    total_price = OrderItem.objects.filter(
        order__customerorder__in=sales
    ).aggregate(
        total=Coalesce(
            Sum(
                F("quantity") * F("book__price"),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            ),
            0,
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )["total"]
    return JsonResponse({
        "books": books,
        "customers": customer,
        "pending_orders": pending,
        "total_sales": str(total_price)
    })
@csrf_exempt
@admin_only
@transaction.atomic
def add_book(request):
    data = json.loads(request.body)
    ISBN = data.get("ISBN")
    Title = data.get("Title")
    author_names = data.get("authors", "")
    author_names = [
        name.strip()
        for name in author_names.split(",")
        if name.strip()
    ]
    publisher_name = data.get("publisher")
    quantity = int(data.get("quantity"))
    threshold = data.get("threshold")
    price = data.get("price")
    publication_year = data.get("publication_year")
    category = data.get("category")

    try:
        publisher = Publisher.objects.get(name=publisher_name)
        authors = []
        for author_name in author_names:
                name_parts = author_name.split(maxsplit=1)
                if len(name_parts) == 2:
                    first_name, last_name = name_parts
                else:
                    return JsonResponse({
                        "success": False,
                        "message": f"Invalid author name: {author_name}"
                    }, status=400)

                try:
                    author = Author.objects.get(
                        first_name=first_name,
                        last_name=last_name
                    )
                    authors.append(author)

                except Author.DoesNotExist:
                    return JsonResponse({
                        "success": False,
                        "message": f"Author {author_name} does not exist"
                    }, status=404)

    except Publisher.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": f"Publisher {publisher_name} does not exist"
        },status=404)


    book = Book.objects.create(
        ISBN=ISBN,
        title = Title,
        publisher = publisher,
        Stock = quantity,
        stock_threshold = threshold,
        price = price,
        publication_year = publication_year,
        category = category,
    )
    for author in authors:
        WritesBook.objects.create(
            book = book,
            author = author,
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
@transaction.atomic
def place_publisher_order(request):
    data = json.loads(request.body)
    publisher_name = data.get('publisher', '')
    ISBN = data.get('ISBN', '')
    quantity = int(data.get('quantity'))
    if not publisher_name or not ISBN:
        return JsonResponse({
            "success": False,
            "message": "Invalid publisher or ISBN"
        },status=400)

    try:
        publisher = Publisher.objects.get(name=publisher_name)
        book = Book.objects.get(ISBN=ISBN)
        order = Order.objects.create(
            OrderDate = timezone.now(),
            price = quantity * book.price,
            OrderType = "Publisher"
        )
        PublisherOrder.objects.create(
            PublisherID=publisher,
            OrderID = order,
            OrderDate = timezone.now(),
            Price = quantity * book.price,
            Status="Pending",
        )
        OrderItem.objects.create(
            order = order,
            book = book,
            quantity = quantity,
        )

    except Publisher.DoesNotExist or Order.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": f"Publisher {publisher_name} does not exist or Book {ISBN} does not exist"
        },status=404)

    return JsonResponse({
        "success": True,
        "message": "Order placed successfully",
    },status=201)

@csrf_exempt
@admin_only
def confirm_order(request,order_id):
    order = get_object_or_404(PublisherOrder, pk=order_id)
    order.Status = "Confirmed"
    order.save()
    return JsonResponse({"success": True, "message": "Order confirmed"})

@csrf_exempt
@admin_only
def total_sales(request):
    start_date = parse_date(request.GET.get("start_date"))
    end_date = parse_date(request.GET.get("end_date"))
    if not start_date or not end_date:
        return JsonResponse({"error": "Invalid dates"}, status=400)
    sales = CustomerOrder.objects.filter(
        Status="Confirmed",
        OrderDate__range=(start_date, end_date)
    )
    total_books = OrderItem.objects.filter(
        order__customerorder__in=sales
    ).aggregate(
        total=Coalesce(Sum("quantity"), 0)
    )["total"]

    total_price = OrderItem.objects.filter(
        order__customerorder__in=sales
    ).aggregate(
        total=Coalesce(
            Sum(
                F("quantity") * F("book__price"),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            ),
            0,
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )["total"]

    return JsonResponse({
        "total_books_sold": total_books,
        "total_sales": total_price
    })
@csrf_exempt
@admin_only
def top_5_customers(request):
    start_date = timezone.now() - timedelta(days=90)
    end_date = timezone.now()

    customers = Customer.objects.annotate(
        total_purchase=Sum(
            "customerorder__Price",
            filter=Q(
                customerorder__Status="Confirmed",
                customerorder__OrderDate__range=(start_date, end_date)
            )
        ),
    total_orders = Count(
        "customerorder",
        filter=Q(
            customerorder__Status="Confirmed",
            customerorder__OrderDate__range=(start_date, end_date)
        ),
        distinct=True
    )
    ).filter(
        total_purchase__isnull=False
    ).order_by('-total_purchase')[:5]


    data = [
        {
            "customer_name": customer.user.first_name + " " +customer.user.last_name,
            "email": customer.user.email,
            "orders": customer.total_orders,
            "total_purchase": customer.total_purchase
        }
        for customer in customers
    ]

    return JsonResponse(data, safe=False)
@csrf_exempt
@admin_only
def top_3_selling_books(request):
    category = request.GET.get("category")
    books = Book.objects.filter(category=category).annotate(
        total_sold=Sum(
            "orderitem__quantity",
            filter=Q(
                orderitem__order__customerorder__Status="Confirmed"
            )
        ),
    total_sales = Sum(
        ExpressionWrapper(
            F("orderitem__quantity") * F("price"),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        ),
        filter=Q(
            orderitem__order__customerorder__Status="Confirmed"
        )
    )
    ).filter(
        total_sold__gt=0
    ).order_by('-total_sales').prefetch_related(
        'writesbook_set__author')[:3]

    data = [
        {
            "ISBN": book.ISBN,
            "Title": book.title,
            "total_sold": book.total_sold,
            "total_sales": book.total_sales,
            "authors": [
                wb.author.first_name + " " + wb.author.last_name
                for wb in book.writesbook_set.all()
            ]
        }
        for book in books
    ]

    return JsonResponse(data, safe=False)

@csrf_exempt
@admin_only
def total_num_of_orders(request):
    isbn = request.GET.get("isbn")
    count = OrderItem.objects.filter(
        book__ISBN=isbn,
        order__publisherorder__isnull=False
    ).aggregate(
        total=Count("order_id", distinct=True)
    )["total"]

    return JsonResponse({
        "ISBN": isbn,
        "times_ordered": count
    })

@csrf_exempt
@admin_only
def pending_orders(request):
    orders = OrderItem.objects.filter(
        order__publisherorder__Status="Pending"
    ).values(
        "order_id",
        "book_id",
        "quantity",
        "order__OrderDate"
    ).order_by(
        "order__OrderDate"
    )

    data = [
        {
            "OrderID": item["order_id"],
            "ISBN": item["book_id"],
            "Quantity": item["quantity"],
            "OrderDate": item["order__OrderDate"]
        }
        for item in orders
    ]

    return JsonResponse(data, safe=False)

@csrf_exempt
@admin_only
def get_publisher_orders(request):
    orders = OrderItem.objects.filter(
        order__OrderType="Publisher"
    ).values(
        "order_id",
        "book_id",
        "quantity",
        "order__OrderDate",
        "order__publisherorder__Status"
    ).order_by(
        "order__OrderDate"
    )

    data = [
        {
            "OrderID": item["order_id"],
            "ISBN": item["book_id"],
            "Quantity": item["quantity"],
            "OrderDate": item["order__OrderDate"],
            "Status": item["order__publisherorder__Status"]
        }
        for item in orders
    ]

    return JsonResponse(data, safe=False)
@csrf_exempt
@admin_only
def get_customers(request):
    customers = Customer.objects.select_related('user').filter(
    user__role='Customer'
)
    data = [
        {
            "customer_id": customer.user.userId,
            "Name": customer.user.first_name + " " + customer.user.last_name,
            "email": customer.user.email,
            "phone": customer.phonenumber,
            "address": customer.shipping_address
        }
        for customer in customers
    ]
    return JsonResponse({"customers": data}, safe=False)
