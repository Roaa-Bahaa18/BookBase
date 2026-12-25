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
    phonenumber = models.CharField(db_column='PhoneNumber', max_length=20)

    class Meta:
        db_table = 'Customer'
        managed = False

class Author(models.Model):
    AuthorId = models.AutoField(primary_key=True,db_column='AuthorID')
    first_name = models.CharField(max_length=100,db_column='FName')
    last_name = models.CharField(max_length=100,db_column='LName')

    class Meta:
        db_table = 'author'
        managed = False

class Publisher(models.Model):
    PublisherId = models.AutoField(primary_key=True,db_column='PublisherID')
    name = models.CharField(max_length=100,db_column='Name')
    class Meta:
        db_table = 'publisher'
        managed = False

class Book(models.Model):
    ISBN = models.AutoField(primary_key=True,db_column='ISBN')
    title = models.CharField(max_length=100,db_column='Title')
    category = models.CharField(max_length=100,db_column='Category')
    price = models.DecimalField(max_digits=10, decimal_places=2,db_column='Price')
    publication_year = models.IntegerField(db_column="PublicationYear")
    Stock = models.IntegerField(db_column='Stock')
    stock_threshold = models.IntegerField(db_column='StockThreshold')
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')

    class Meta:
        db_table = 'book'
        managed = False

class WritesBook(models.Model):
    pk = models.CompositePrimaryKey("book_id", "author_id")
    author = models.ForeignKey(Author, on_delete=models.CASCADE, db_column='AuthorID')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, db_column='ISBN')

    class Meta:
        db_table = 'writes_book'
        managed = False

class PublisherAddress(models.Model):
    pk = models.CompositePrimaryKey("publisher_id","Address")
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')
    Address = models.CharField(max_length=300,db_column='Address')

    class Meta:
        db_table = 'publisheraddress'
        managed = False

class PublisherPhone(models.Model):
    pk = models.CompositePrimaryKey("publisher_id","Phone")
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, db_column='PublisherID')
    Phone = models.CharField(max_length=13,db_column='PhoneNumber')

    class Meta:
        db_table = 'publisherphone'
        managed = False

class Order(models.Model):
    OrderId = models.AutoField(primary_key=True)
    OrderDate = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    OrderType = models.CharField(max_length=20)

    class Meta:
        db_table = 'order'
        managed = False

class PublisherOrder(models.Model):
    OrderID = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column="OrderID"
    )
    OrderDate = models.DateField(db_column='OrderDate')
    Price = models.DecimalField(max_digits=10, decimal_places=2,db_column='Price')

    Status = models.CharField(max_length=50,db_column='Status')

    PublisherID = models.ForeignKey(
        "Publisher",
        on_delete=models.CASCADE,
        db_column="PublisherID"
    )
    class Meta:
        managed = False
        db_table = 'publisherorder'

class CustomerOrder(models.Model):
    OrderID = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column="OrderID"
    )

    OrderDate = models.DateField(db_column='OrderDate')

    Price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        db_column='Price'
    )

    Status = models.CharField(
        max_length=50,
        db_column='Status'
    )

    CustomerID = models.ForeignKey(
        "Customer",
        on_delete=models.CASCADE,
        db_column="CustomerID"
    )

    CardNumber = models.ForeignKey(
        "CreditCard",
        on_delete=models.DO_NOTHING,
        db_column="CardNumber"
    )

    class Meta:
        managed = False
        db_table = 'customerorder'

class OrderItem(models.Model):
    pk = models.CompositePrimaryKey("order_id","book_id")
    order = models.ForeignKey(Order, on_delete=models.CASCADE, db_column='OrderID')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, db_column='ISBN')
    quantity = models.IntegerField(db_column='Quantity')

    class Meta:
        managed = False
        db_table = 'orderitem'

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


class CreditCard(models.Model):
    CardNumber = models.CharField(
        max_length=30,
        primary_key=True,
        db_column="CardNumber"
    )
    ExpiryDate = models.DateField(db_column="ExpiryDate")
    CustomerID = models.ForeignKey(
        Customer,
        on_delete=models.DO_NOTHING,
        db_column="CustomerID",
        related_name="credit_cards"
    )

    class Meta:
        managed = False
        db_table = "creditcard"