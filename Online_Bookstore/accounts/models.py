from django.db import models
from books.models import Customer, Book

# Create your models here.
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
    pk = models.CompositePrimaryKey("cart_id", "book_id")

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
        db_table = 'CartItem'
        managed = False
