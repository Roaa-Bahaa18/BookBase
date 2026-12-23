from django.contrib.auth import user_logged_in
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import update_last_login
from django.db import models

# Create your models here.
user_logged_in.disconnect(update_last_login, dispatch_uid="update_last_login")
class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra):
        user = self.model(email=self.normalize_email(email), username=username, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra):
        extra.setdefault("role", "Admin")
        return self.create_user(email, username, password, **extra)

class User(AbstractBaseUser):
    last_login = None

    userId = models.AutoField(primary_key=True,db_column='UserID')
    username = models.CharField(max_length=100,db_column='Username')
    email = models.EmailField(unique=True,db_column='Email')
    password = models.CharField(max_length=256,db_column="PasswordHash")
    last_name = models.CharField(max_length=100,db_column='FName')
    first_name = models.CharField(max_length=100,db_column='LName')
    role = models.CharField(max_length=50,default="Customer",db_column='Role')

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = 'User'
        managed = False

    @property
    def is_staff(self):
        return self.role == "Admin"

    @property
    def is_active(self):
        return True

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff

class Customer(models.Model):
    user = models.OneToOneField(User,primary_key=True, on_delete=models.CASCADE, db_column='UserID')
    shipping_address = models.CharField(max_length=300,db_column='ShippingAddress')

    class Meta:
        db_table = 'Customer'
        managed = False

class Customerphone(models.Model):
    pk = models.CompositePrimaryKey('customer_id', 'phonenumber')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, db_column='CustomerID')  # Field name made lowercase.
    phonenumber = models.CharField(db_column='PhoneNumber', max_length=20)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'customerphone'

class Author(models.Model):
    AuthorId = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    class Meta:
        db_table = 'Authors'
        managed = False

class Publisher(models.Model):
    PublisherId = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    class Meta:
        db_table = 'Publishers'
        managed = False

class Book(models.Model):
    ISBN = models.AutoField(primary_key=True)
    title = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    publication_year = models.IntegerField()
    Stock = models.IntegerField()
    stock_threshold = models.IntegerField()
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')

    class Meta:
        db_table = 'Books'
        managed = False

class WritesBook(models.Model):
    pk = models.CompositePrimaryKey("book_id", "author_id")
    author = models.ForeignKey(Author, on_delete=models.CASCADE, db_column='AuthorID')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, db_column='ISBN')

    class Meta:
        db_table = 'Writes_book'
        managed = False

class PublisherAddress(models.Model):
    pk = models.CompositePrimaryKey("publisher_id","Address")
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')
    Address = models.CharField(max_length=300)

    class Meta:
        db_table = 'PublisherAddress'
        managed = False

class PublisherPhone(models.Model):
    pk = models.CompositePrimaryKey("publisher_id","Phone")
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')
    Phone = models.CharField(max_length=13)

    class Meta:
        db_table = 'PublisherPhone'
        managed = False

class Order(models.Model):
    OrderId = models.AutoField(primary_key=True)
    OrderDate = models.DateTimeField()
    Status = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'Orders'
        managed = False

class PublisherOrder(models.Model):
    OrderID = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column="OrderID"
    )
    OrderDate = models.DateTimeField()
    Price = models.DecimalField(max_digits=10, decimal_places=2)

    Status = models.CharField(max_length=50)

    PublisherID = models.ForeignKey(
        "Publisher",
        on_delete=models.CASCADE,
        db_column="PublisherID"
    )
    class Meta:
        db_table = 'PublisherOrder'

class CustomerOrder(models.Model):
    OrderID = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column="OrderID"
    )
    OrderDate = models.DateTimeField()
    Price = models.DecimalField(max_digits=10, decimal_places=2)
    Status = models.CharField(max_length=50)
    CustomerID = models.ForeignKey("Customer", on_delete=models.CASCADE, db_column="CustomerID")

    class Meta:
        db_table = 'CustomerOrder'

class OrderItem(models.Model):
    pk = models.CompositePrimaryKey("order_id","book_id")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, db_column='OrderID')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, db_column='ISBN')
    quantity = models.IntegerField()

    class Meta:
        db_table = 'OrderItem'
        managed = False

class ShoppingCart(models.Model):
    CartID = models.AutoField(primary_key=True)
    NoOfItems = models.IntegerField(default=0)

    customer = models.OneToOneField(
        Customer,
        on_delete=models.DO_NOTHING,
        db_column='CustomerID',
        related_name='shopping_cart'
    )

    class Meta:
        db_table = 'ShoppingCart'
        managed = False

class CartItem(models.Model):
    pk = models.CompositePrimaryKey('cart_id', 'book_id')

    cart = models.ForeignKey(
        ShoppingCart,
        on_delete=models.DO_NOTHING,
        db_column='CartID'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.DO_NOTHING,
        db_column='ISBN'
    )

    quantity = models.IntegerField()

    class Meta:
        db_table = 'cartitem'
        managed = False