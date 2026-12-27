"""
URL configuration for Online_Bookstore project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from books import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/publisher_orders/', views.get_publisher_orders, name='get_publisher_orders'),
    path('books/pending_orders/',views.pending_orders,name='pending_orders'),
    path('register/',views.hrefregister, name='hrefregister'),
    path('forgotpass/',views.hrefforgotpassword, name='hrefforgotpassword'),
    path('admin-page/',views.admin_page, name='admin_page'),
    path('books/getbooks/', views.get_books, name='get_books'),
    path('books/getcount/',views.get_count,name='get_count'),
    path('books/search/title/', views.get_book_by_title,name='get_books_by_title'),
    path('books/search/category/', views.get_book_by_category,name='get_books_by_category'),
    path('books/search/author/', views.get_book_by_author,name='get_books_by_author'),
    path('books/search/publisher/', views.get_book_by_publisher,name='get_books_by_publisher'),
    path('admin/getcustomers/',views.get_customers,name='get_customers'),
    path('auth/forgot-password/', views.forgot_password, name='forgot_password'),
    path('auth/login/', views.login_user, name='login_user'),
    path('books/addbook/', views.add_book, name='add_book'),
    path('books/total_sales/',views.total_sales,name='total_sales'),
    path('books/top_5_customers/',views.top_5_customers,name='top_5_customers'),
    path('books/top_3_selling_books/',views.top_3_selling_books,name='top_3_selling_books'),
    path('books/total_num_of_orders/',views.total_num_of_orders,name='total_num_of_orders'),
    path('books/place_publisher_order/',views.place_publisher_order,name='place_publisher_order'),
    path('books/<str:isbn>/', views.get_book_by_isbn, name='get_book_by_isbn'),
    path('books/modifybook/<str:isbn>/', views.modify_book, name='modify_book'),
    path('books/confirmorder/<str:order_id>/', views.confirm_order, name='confirm_order'),
   

    path('auth/register/', views.register, name='register'),
    path('auth/profile/', views.edit_profile, name='edit_profile'),
    path('auth/change-password/', views.change_password, name='change_password'),
    path('auth/logout/', views.logout_user, name='logout_user'),
    
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('cart/checkout/', views.checkout, name='checkout'),
    path('orders/history/', views.view_past_orders, name='view_past_orders'),
    path('customer/get_profile/',views.get_profile, name='get_profile'),
    path('customer/books/search/', views.customer_search_books, name='customer_search_books'),
    path('login/', views.hrefLogin, name='hreflogin'),
    path('customer-page/', views.customer_page, name='customer_page'),
    path('cart-page/', views.cart_page, name='cart_page'),
    path('profile-page/', views.profile_page, name='profile_page'),
]
