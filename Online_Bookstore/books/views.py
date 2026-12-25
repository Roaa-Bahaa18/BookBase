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
from .models import (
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

def home(request):
    return render(request, 'Auth/Login.html')
def cart_page(request):
    return render(request, 'Customer/Cart.html')
def profile_page(request):
    return render(request, 'Customer/Profile.html')
@ensure_csrf_cookie
def hrefregister(request):
    return render(request, 'Auth/Register.html')
def hrefLogin(request):
    return render(request, 'Auth/Login.html')
def hrefforgotpassword(request):
    return render(request, 'Auth/ForgotPassword.html')
def admin_page(request):
    return render(request, 'Admin/Adminpage.html')
def admin_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=401)
        if request.user.role != "Admin":
            return JsonResponse({"error": "Access denied"}, status=403)
        return view_func(request, *args, **kwargs)
    return wrapper

def customer_page(request):
    return render(request, 'Customer/Customerpage.html')
@csrf_exempt
def login_user(request):

    data = json.loads(request.body)
    user = authenticate(request, username=data.get("email"), password=data.get("password"))
    if user is None:
        return JsonResponse({"error": "Invalid email or password"}, status=401)
    login(request, user)
    request.session['role']= user.role
    return JsonResponse({"message": "Login successful", "role": user.role,"username": user.username})

def structdata(books):
    books_data = []

    for book in books:
        books_data.append({
            'ISBN': book.ISBN,
            'title': book.title,
            'category': book.category,
            'price': str(book.price),
            'publication_year': book.publication_year,
            'Stock': str(book.Stock),
            'stock_threshold': str(book.stock_threshold),
            'publisher': book.publisher.name,
            'authors': [
                writes_book.author.first_name + " " + writes_book.author.last_name
                for writes_book in book.writesbook_set.all()
            ]
        })
    return books_data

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


#Search functionalities
def get_books(request):
    books = Book.objects.select_related('publisher').prefetch_related(
        'writesbook_set__author'
    )
    books_data = structdata(books)
    return JsonResponse({'books': books_data})

def get_book_by_isbn(request,isbn):
    book = get_object_or_404(
        Book.objects.select_related('publisher').prefetch_related(
            'writesbook_set__author'
        ),
        pk=isbn
    )
    book_data = structdata(book)
    return JsonResponse({'book': book_data})

def get_book_by_title(request):
    word = request.GET.get('title', '')
    books = Book.objects.filter(title__icontains=word).select_related(
        'publisher'
    ).prefetch_related(
        'writesbook_set__author'
    )
    books_data = structdata(books)
    return JsonResponse({'books': books_data})

def get_book_by_category(request):
    category = request.GET.get('category', '')
    books = Book.objects.filter(category__icontains=category).select_related(
        'publisher'
    ).prefetch_related(
        'writesbook_set__author'
    )
    books_data = structdata(books)
    return JsonResponse({'books': books_data})

def get_book_by_author(request):
    author = request.GET.get('author', '')
    books = Book.objects.filter(
        writesbook__author__name__icontains=author
    ).select_related(
        'publisher'
    ).prefetch_related(
        'writesbook_set__author'
    ).distinct()
    books_data = structdata(books)
    return JsonResponse({'books': books_data})

def get_book_by_publisher(request):
    publisher = request.GET.get('publisher', '')
    books = Book.objects.filter(
        publisher__name__icontains=publisher
    ).select_related(
        'publisher'
    ).prefetch_related(
        'writesbook_set__author'
    )
    books_data = structdata(books)
    return JsonResponse({'books': books_data})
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
        )
        PublisherOrder.objects.create(
            PublisherID=publisher,
            OrderID = order,
            OrderDate = order.OrderDate,
            Price = order.price,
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
    customer_fields = ["phone_number", "shipping_address"]

    for field in user_fields:
        if field in data:
            setattr(user, field, data[field])

    for field in customer_fields:
        if field in data:
            setattr(customer, field, data[field])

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
            "phone_number": customer.phone_number,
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
def add_to_cart(request):
    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            raise ValueError

        isbn = int(data.get("ISBN"))
        quantity = data.get("quantity", 1)

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError

        if quantity <= 0:
            raise ValueError

    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse(
            {"error": "Valid ISBN and positive quantity required"},
            status=400
        )

    try:
        book = Book.objects.get(ISBN=isbn)
    except Book.DoesNotExist:
        return JsonResponse(
            {"error": "Book not found"},
            status=404
        )

    if book.Stock < quantity:
        return JsonResponse(
            {"error": "Insufficient stock"},
            status=400
        )

    customer = Customer.objects.get(user=request.user)

    with transaction.atomic():

        cart, created = ShoppingCart.objects.get_or_create(
            customer=customer,
            defaults={"NoOfItems": 0}
        )

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            book=book,
            defaults={"quantity": quantity}
        )

        if not created:
            new_quantity = item.quantity + quantity

            if new_quantity > book.Stock:
                return JsonResponse(
                    {"error": "Requested quantity exceeds available stock"},
                    status=400
                )

            item.quantity = new_quantity
            item.save()

        cart.NoOfItems = (
                CartItem.objects.filter(cart=cart)
                .aggregate(total=Sum("quantity"))["total"] or 0
        )

        cart.save()

    return JsonResponse({
        "message": "Book added to cart successfully",
        "ISBN": book.ISBN,
        "title": book.title,
        "quantity": item.quantity
    }, status=201)


@csrf_exempt
@customer_only
def view_cart(request):
    customer = Customer.objects.get(user=request.user)

    try:
        cart = ShoppingCart.objects.get(customer=customer)

    except ShoppingCart.DoesNotExist:
        return JsonResponse({
            "items": [],
            "total_items": 0,
            "total_price": "0.00"
        })

    cart_items = CartItem.objects.filter(
        cart=cart
    ).select_related("book")

    items = []
    total_price = Decimal("0.00")
    total_items = 0

    for item in cart_items:
        book = item.book
        subtotal = book.price * item.quantity
        items.append({
            "ISBN": book.ISBN,
            "title": book.title,
            "unit_price": str(book.price),
            "quantity": item.quantity,
            "subtotal": str(subtotal)
        })

        total_price += subtotal
        total_items += item.quantity

    return JsonResponse({
        "items": items,
        "total_items": total_items,
        "total_price": str(total_price)
    })


@csrf_exempt
@customer_only
def remove_from_cart(request):
    try:
        data = json.loads(request.body)
        isbn = int(data.get("ISBN"))

    except (ValueError, TypeError, json.JSONDecodeError, AttributeError):
        return JsonResponse(
            {"error": "Valid ISBN required"},
            status=400
        )

    customer = Customer.objects.get(user=request.user)

    try:
        cart = ShoppingCart.objects.get(customer=customer)

    except ShoppingCart.DoesNotExist:
        return JsonResponse(
            {"error": "Shopping cart not found"},
            status=404
        )

    try:
        item = CartItem.objects.get(
            cart=cart,
            book__ISBN=isbn
        )

    except CartItem.DoesNotExist:
        return JsonResponse(
            {"error": "Book not found in shopping cart"},
            status=404
        )

    with transaction.atomic():

        item.delete()
        cart.NoOfItems = (
                CartItem.objects.filter(cart=cart)
                .aggregate(total=Sum("quantity"))["total"] or 0
        )

        cart.save()

    return JsonResponse({
        "message": "Book removed from shopping cart successfully",
        "remaining_items": cart.NoOfItems
    })


@csrf_exempt
@customer_only
def clear_cart(request):
    customer = Customer.objects.get(user=request.user)
    try:
        cart = ShoppingCart.objects.get(customer=customer)

    except ShoppingCart.DoesNotExist:
        return JsonResponse({
            "message": "Shopping cart is already empty"
        })

    with transaction.atomic():
        CartItem.objects.filter(cart=cart).delete()
        cart.NoOfItems = 0
        cart.save()

    return JsonResponse({
        "message": "Shopping cart cleared successfully"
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


def validate_card_number(card_number):
    card_number = card_number.replace(" ", "").replace("-", "")
    return card_number.isdigit() and 13 <= len(card_number) <= 19

    ## not sure if we should check for a *REAL* credit card or not (uncomment if we should,later.)

    # digits = [int(d) for d in card_number]
    # checksum = 0
    # for i in range(len(digits) - 1, -1, -1):
    #     digit = digits[i]
    #     if (len(digits) - 1 - i) % 2 == 1:
    #         digit *= 2
    #         if digit > 9:
    #             digit -= 9
    #     checksum += digit
    # return checksum % 10 == 0


def validate_expiry_date(expiry_date):
    try:
        expiry = datetime.strptime(expiry_date, "%m/%y")
        today = timezone.localdate()
        return (
                expiry.year > today.year or
                (expiry.year == today.year and expiry.month >= today.month)
        )

    except (ValueError, TypeError):
        return False



@csrf_exempt
@customer_only
def checkout(request):
    try:
        data = json.loads(request.body)
        card_number = data.get("card_number", "").replace(" ", "").replace("-", "")
        expiry_date = data.get("expiry_date", "").strip()

        if not validate_card_number(card_number):
            return JsonResponse({"error": "Invalid credit card number"}, status=400)
        if not validate_expiry_date(expiry_date):
            return JsonResponse({"error": "Invalid or expired date"}, status=400)

        customer = Customer.objects.get(user=request.user)

        with transaction.atomic():
            cart = ShoppingCart.objects.select_for_update().get(customer=customer)
            cart_items = list(CartItem.objects.filter(cart=cart))

            if not cart_items:
                return JsonResponse({"error": "Your shopping cart is empty"}, status=400)

            books = {
                b.ISBN: b
                for b in Book.objects.select_for_update().filter(
                    ISBN__in=[i.book_id for i in cart_items]
                )
            }

            for item in cart_items:
                if books[item.book_id].Stock < item.quantity:
                    return JsonResponse(
                        {"error": f"Insufficient stock for {books[item.book_id].title}"},
                        status=400
                    )

            credit_card, _ = CreditCard.objects.get_or_create(
                CardNumber=card_number,
                defaults={
                    "ExpiryDate": datetime.strptime(expiry_date, "%m/%y").date(),
                    "CustomerID": customer
                }
            )

            if credit_card.CustomerID_id != customer.pk:
                return JsonResponse(
                    {"error": "This card belongs to another customer"},
                    status=400
                )

            total_price = sum(books[i.book_id].price * i.quantity for i in cart_items)
            today = timezone.localdate()

            order = Order.objects.create(
                OrderDate=today, price=total_price, OrderType="Online"
            )
            CustomerOrder.objects.create(
                OrderID=order, OrderDate=today, Price=total_price,
                Status="Confirmed", CustomerID=customer, CardNumber=credit_card
            )

            for item in cart_items:
                book = books[item.book_id]
                OrderItem.objects.create(order=order, book=book, quantity=item.quantity)
                book.Stock -= item.quantity
                book.save(update_fields=["Stock"])

            CartItem.objects.filter(cart=cart).delete()
            cart.NoOfItems = 0
            cart.save(update_fields=["NoOfItems"])

        return JsonResponse({"message": "Checkout completed successfully"})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({"error": str(e)}, status=500)
