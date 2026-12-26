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

#Search functionalities
@csrf_exempt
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