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
from torch.distributed.elastic.multiprocessing.redirects import redirect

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

def customer_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=401)
        if request.user.role != "Customer":
            return JsonResponse({"error": "Access denied"}, status=403)
        return view_func(request, *args, **kwargs)

    return wrapper
@customer_only
def get_profile(request):
    user = request.user
    customer = get_object_or_404(Customer, user=user)

    return JsonResponse({
        'id': user.userId,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'phone': customer.phonenumber,
        'address': customer.shipping_address
    })

@csrf_exempt
def register(request):
    data = json.loads(request.body)
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    phone_number = data.get("phone_number")
    shipping_address = data.get("shipping_address")

    required_fields = {
        "username": username,
        "email": email,
        "password": password,
        "first_name": first_name,
        "last_name": last_name,
        "phone_number": phone_number,
        "shipping_address": shipping_address
    }

    missing_fields = [
        field for field, value in required_fields.items()
        if not isinstance(value, str) or not value.strip()
    ]

    if missing_fields:
        return JsonResponse({
            "error": "Missing required fields",
            "fields": missing_fields
        }, status=400)

    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({
            "error": "Invalid email address"
        }, status=400)

    if User.objects.filter(username=username).exists():
        return JsonResponse({
            "error": "Username already exists"
        }, status=400)

    if User.objects.filter(email=email).exists():
        return JsonResponse({
            "error": "Email already exists"
        }, status=400)

    try:
        with transaction.atomic():

            print("BEFORE USER")

            user = User.objects.create_user(
                email=email,
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role="Customer"
            )
            print("USER CREATED:", user.userId)
            customer = Customer.objects.get(user=user)
            customer.shipping_address = shipping_address
            customer.phonenumber = phone_number
            customer.save()

            print("CUSTOMER CREATED:", customer.user_id)
            print("PHONE CREATED")
    except IntegrityError as e:
        print("REGISTRATION DATABASE ERROR:", e)
        return JsonResponse({
            "error": str(e)
        }, status=400)

    return JsonResponse({
        "message": "Customer account created successfully",
        "username": user.username,
        "email": user.email
    }, status=201)


@csrf_exempt
@customer_only
def edit_profile(request):
    data = json.loads(request.body)
    if not isinstance(data, dict):
        return JsonResponse({"error": "JSON object required"}, status=400)

    user = request.user

    try:
        customer = Customer.objects.get(user=user)
    except Customer.DoesNotExist:
        return JsonResponse({"error": "Customer profile not found"}, status=404)

    allowed_fields = [
        "username",
        "email",
        "first_name",
        "last_name",
        "phone_number",
        "shipping_address"
    ]

    if not any(field in data for field in allowed_fields):
        return JsonResponse({
            "error": "No profile information provided"
        }, status=400)

    for field in allowed_fields:
        if field in data:
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                return JsonResponse({
                    "error": f"{field} cannot be empty"
                }, status=400)

    if "email" in data:
        try:
            validate_email(data["email"])
        except ValidationError:
            return JsonResponse({"error": "Invalid email"}, status=400)

    if "username" in data:
        if User.objects.filter(
                username=data["username"]
        ).exclude(pk=user.pk).exists():
            return JsonResponse({
                "error": "Username already exists"
            }, status=400)

    if "email" in data:
        if User.objects.filter(
                email=data["email"]
        ).exclude(pk=user.pk).exists():
            return JsonResponse({
                "error": "Email already exists"
            }, status=400)

    # update
    user_fields = ["username", "email", "first_name", "last_name"]
    customer_fields = {
        "phone_number": "phonenumber",
        "shipping_address": "shipping_address"
    }

    for field in user_fields:
        if field in data:
            setattr(user, field, data[field])

    for data_field, model_field in customer_fields.items():
        if data_field in data:
            setattr(customer, model_field, data[data_field])

    try:
        with transaction.atomic():
            user.save()
            customer.save()

    except IntegrityError:
        return JsonResponse({
            "error": "Could not update profile. Check for duplicate information."
        }, status=400)

    return JsonResponse({
        "message": "Profile updated successfully",
        "profile": {
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone_number": customer.phonenumber,
            "shipping_address": customer.shipping_address
        }
    }, status=200)


@csrf_exempt
@customer_only
def change_password(request):
    data = json.loads(request.body)
    if not isinstance(data, dict):
        return JsonResponse({"error": "JSON object required"}, status=400)

    current_password = data.get("current_password")
    new_password = data.get("new_password")
    confirm_password = data.get("confirm_password")

    if not current_password or not new_password or not confirm_password:
        return JsonResponse({
            "error": "All password fields are required"
        }, status=400)

    user = request.user

    if not user.check_password(current_password):
        return JsonResponse({
            "error": "Current password is incorrect"
        }, status=400)

    if new_password != confirm_password:
        return JsonResponse({
            "error": "New passwords do not match"
        }, status=400)

    if current_password == new_password:
        return JsonResponse({
            "error": "New password must be different from current password"
        }, status=400)

    user.set_password(new_password)
    user.save()
    update_session_auth_hash(request, user)

    return JsonResponse({
        "message": "Password changed successfully"
    }, status=200)


@csrf_exempt
@customer_only
def logout_user(request):
    try:
        customer = Customer.objects.get(user=request.user)
        cart = ShoppingCart.objects.get(customer=customer)
        with transaction.atomic():
            CartItem.objects.filter(cart=cart).delete()
            cart.NoOfItems = 0
            cart.save()
    except (Customer.DoesNotExist, ShoppingCart.DoesNotExist):
        pass
    logout(request)
    return JsonResponse({"message": "Logged out successfully"})


@csrf_exempt
@customer_only
def customer_search_books(request):
    books = Book.objects.select_related("publisher").all()
    isbn = request.GET.get("isbn")
    title = request.GET.get("title")
    category = request.GET.get("category")
    price = request.GET.get("price")
    publication_year = request.GET.get("publication_year")
    stock = request.GET.get("stock")
    stock_threshold = request.GET.get("stock_threshold")
    author = request.GET.get("author")
    publisher = request.GET.get("publisher")

    try:
        if isbn:
            books = books.filter(ISBN=int(isbn))
        if title:
            books = books.filter(title__icontains=title)
        if category:
            books = books.filter(category__icontains=category)
        if price:
            books = books.filter(price=price)
        if publication_year:
            books = books.filter(publication_year=int(publication_year))
        if stock:
            books = books.filter(Stock=int(stock))
        if stock_threshold:
            books = books.filter(stock_threshold=int(stock_threshold))
        if author:
            books = books.filter(
                Q(writesbook__author__first_name__icontains=author) |
                Q(writesbook__author__last_name__icontains=author)
            )
        if publisher:
            books = books.filter(publisher__name__icontains=publisher)

    except (ValueError, TypeError, ValidationError):
        return JsonResponse(
            {"error": "Invalid numeric search value"},
            status=400
        )

    books = books.distinct().prefetch_related("writesbook_set__author")

    results = []
    for book in books:
        authors = [
            f"{w.author.first_name} {w.author.last_name}"
            for w in book.writesbook_set.all()
        ]
        results.append({
            "ISBN": book.ISBN,
            "title": book.title,
            "category": book.category,
            "price": str(book.price),
            "publication_year": book.publication_year,
            "publisher": book.publisher.name,
            "authors": authors,
            "Stock": book.Stock,
            "available": book.Stock > 0
        })

    return JsonResponse({
        "count": len(results),
        "books": results
    })

@csrf_exempt
@customer_only
def view_past_orders(request):
    try:
        customer = Customer.objects.get(user=request.user)
        orders = Order.objects.filter(
            customerorder__CustomerID=customer
       # ).select_related(
          #  "PublisherId"
        ).prefetch_related(
            Prefetch(
                "orderitem_set",
                queryset=OrderItem.objects.select_related("book")
            )
        ).order_by("-OrderDate")

        orders_data = []

        for order in orders:

            books = []

            for item in order.orderitem_set.all():
                books.append({
                    "ISBN": item.book.ISBN,
                    "title": item.book.title,
                    "quantity": item.quantity,
                    "current_unit_price": str(item.book.price)
                })
            orders_data.append({
                "order_number": order.OrderId,
                "order_date": order.OrderDate.isoformat(),
                #"status": order.Status,
                "status": order.customerorder.Status,
                "order_type": order.OrderType,
                "publisher": None,
                "books": books,
                "total_price": str(order.customerorder.Price)
            })

        return JsonResponse({
            "orders": orders_data,
            "total_orders": len(orders_data)
        }, status=200)

    except Customer.DoesNotExist:
        return JsonResponse(
            {"error": "Customer profile not found"},
            status=404
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse(
            {"error": str(e)},
            status=500
        )
