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
def customer_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=401)
        if request.user.role != "Customer":
            return JsonResponse({"error": "Access denied"}, status=403)
        return view_func(request, *args, **kwargs)

    return wrapper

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
            print(cart_items)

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
                OrderDate=today, price=total_price, OrderType="Customer"
            )
            CustomerOrder.objects.create(
                OrderID=order, OrderDate=today, Price=total_price,
                Status="Confirmed", CustomerID=customer, CardNumber=credit_card
            )

            for item in cart_items:
                book = books[item.book_id]
                order_item = OrderItem.objects.create(order=order, book=book, quantity=item.quantity)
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
