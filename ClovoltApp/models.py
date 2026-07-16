from django.db import models
from django.conf import settings
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.models import User


class ClovoltStyle (models.Model) :
    imazh_clovoltStyle = models.ImageField(upload_to="clovolt_style_images/", null=True, blank=True)
    
class HomeShop(models.Model):
    imazh_HomeShop = models.ImageField(upload_to="home_shop_images/", null=True, blank=True)
    name_product = models.TextField(max_length=100, null=True, blank=True)
    price_product = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    old_price = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return str(self.name_product)
    

class Blog(models.Model):
    image_blog = models.ImageField(upload_to="blog_images", null=True, blank=True)
    name_blog = models.CharField(max_length=210, null=True, blank=True)
    description_blog = models.TextField(max_length=500, null=True, blank=True)
    date_blog = models.CharField(max_length=20, null=True, blank=True)
 
    content = models.TextField(null=True, blank=True)  
    author = models.CharField(max_length=100, null=True, blank=True, default="Admin")
    category = models.CharField(max_length=50, null=True, blank=True, default="Fashion")
    read_time = models.IntegerField(null=True, blank=True, default=5) 
    
    def __str__(self):
        return self.name_blog


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("men", "Men"),
        ("women", "Women"),
    ]

    name_product = models.CharField(max_length=120, null=True, blank=True)
    price_product = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="products_images/", null=True, blank=True)

    sku = models.CharField(max_length=50, unique=True, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    category = models.CharField(
        max_length=10,
        choices=CATEGORY_CHOICES,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name_product

class Contact(models.Model):
    contact_name = models.CharField(max_length=100, null=True, blank=True)
    contact_email=models.EmailField(null=True,blank=True)
    contact_message = models.TextField(max_length=2500, null=True, blank=True)
    def __str__(self):
        return f"{self.contact_name}"
    

class Order(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name  = models.CharField(max_length=100, null=True, blank=True)
    email      = models.EmailField(max_length=150, null=True, blank=True)
    street     = models.CharField(max_length=100, null=True, blank=True)
    city       = models.CharField(max_length=100, null=True, blank=True)
    state      = models.CharField(max_length=100, null=True, blank=True)
    zipcode    = models.CharField(max_length=100, null=True, blank=True)
    country    = models.CharField(max_length=100, null=True, blank=True)
    phone      = models.CharField(max_length=100, null=True, blank=True)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    delivery = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    total    = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    promo_code = models.CharField(max_length=50,null=True, blank=True)
    stripe_payment_intent = models.CharField(max_length=255, blank=True, null=True)
    paid = models.BooleanField(default=False, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"

    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    qty = models.PositiveIntegerField()

    @property
    def total_price(self):
        return self.price * self.qty
    
    def __str__(self):
        return f"{self.product} x {self.qty}"
