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
    path('books/', admin.site.urls),
    path('books/', views.get_books, name='get_books'),
    path('books/<str:isbn>/', views.get_book_by_isbn, name='get_book_by_isbn'),
    path('books/search/title/', views.get_book_by_title,name='get_books_by_title'),
    path('books/search/category/', views.get_book_by_category,name='get_books_by_category'),
    path('books/search/author/', views.get_book_by_author,name='get_books_by_author'),
    path('books/search/publisher/', views.get_book_by_publisher,name='get_books_by_publisher'),

    path('auth/login/', views.login_user, name='login_user'),
    path('books/addbook/', views.add_book, name='add_book'),
    path('books/modifybook/<str:isbn>/', views.modify_book, name='modify_book'),
    path('books/confirmorder/<str:order_id>/', views.confirm_order, name='confirm_order'),
    path('books/total_sales/',views.total_sales,name='total_sales'),
    path('books/top_5_customers/',views.top_5_customers,name='top_5_customers'),
    path('books/top_3_selling_books/',views.top_3_selling_books,name='top_3_selling_books'),
    path('books/total_num_of_orders/<str:isbn>/',views.total_num_of_orders,name='total_num_of_orders'),
    path('books/pending_orders',views.pending_orders,name='pending_orders'),

]
