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

@csrf_exempt
def login_user(request):

    data = json.loads(request.body)
    user = authenticate(request, username=data.get("email"), password=data.get("password"))
    if user is None:
        return JsonResponse({"error": "Invalid email or password"}, status=401)
    login(request, user)
    request.session['role']= user.role
    return JsonResponse({"message": "Login successful", "role": user.role,"username": user.username})

@csrf_exempt
def forgot_password(request):
    if request.method != "POST":
        return JsonResponse({
            "message": "Only POST requests are allowed"
        }, status=405)

    try:
        data = json.loads(request.body)

        email = data.get("email")
        password = data.get("password")
        confirm_password = data.get("confirmPassword")

        if not email or not password or not confirm_password:
            return JsonResponse({
                "message": "All fields are required"
            }, status=400)

        if password != confirm_password:
            return JsonResponse({
                "message": "Passwords do not match"
            }, status=400)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return JsonResponse({
                "message": "No account found with this email"
            }, status=404)

        user.set_password(password)
        user.save()

        return JsonResponse({
            "message": "Password reset successfully!"
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "message": "Invalid JSON data"
        }, status=400)