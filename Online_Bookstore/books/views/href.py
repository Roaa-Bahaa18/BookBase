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
def customer_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=401)
        if request.user.role != "Customer":
            return JsonResponse({"error": "Access denied"}, status=403)
        return view_func(request, *args, **kwargs)

    return wrapper

def home(request):
    return render(request, 'Auth/Login.html')
@csrf_exempt
@customer_only
def cart_page(request):
    return render(request, 'Customer/Cart.html')
@csrf_exempt
@customer_only
def profile_page(request):
    return render(request, 'Customer/Profile.html')
@ensure_csrf_cookie
def hrefregister(request):
    return render(request, 'Auth/Register.html')
def hrefLogin(request):
    return render(request, 'Auth/Login.html')
def hrefforgotpassword(request):
    return render(request, 'Auth/ForgotPassword.html')
@csrf_exempt
@admin_only
def admin_page(request):
    return render(request, 'Admin/Adminpage.html')
@csrf_exempt
@customer_only
def customer_page(request):
    return render(request, 'Customer/Customerpage.html')