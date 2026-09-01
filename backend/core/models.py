from django.contrib.auth.models import User
from django.db import models

class Profile(models.Model):
    ROLE_CHOICES=[("customer","Customer"),("restaurant","Restaurant"),("rider","Rider"),("admin","Admin")]
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name="profile")
    role=models.CharField(max_length=20,choices=ROLE_CHOICES,default="customer")
    phone=models.CharField(max_length=20,blank=True)
    address=models.TextField(blank=True)
    def __str__(self): return f"{self.user.username} ({self.role})"

class Restaurant(models.Model):
    owner=models.OneToOneField(User,on_delete=models.CASCADE,related_name="restaurant",null=True,blank=True)
    name=models.CharField(max_length=120)
    description=models.TextField(blank=True)
    address=models.TextField()
    latitude=models.FloatField(default=17.385)
    longitude=models.FloatField(default=78.4867)
    image=models.ImageField(upload_to="restaurants/",blank=True,null=True)
    approved=models.BooleanField(default=True)
    is_open=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Category(models.Model):
    name=models.CharField(max_length=80,unique=True)
    def __str__(self): return self.name

class Product(models.Model):
    restaurant=models.ForeignKey(Restaurant,on_delete=models.CASCADE,related_name="products")
    category=models.ForeignKey(Category,on_delete=models.SET_NULL,null=True,blank=True,related_name="products")
    name=models.CharField(max_length=120)
    description=models.TextField(blank=True)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    image=models.ImageField(upload_to="products/",blank=True,null=True)
    available=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Address(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="addresses")
    label=models.CharField(max_length=50,default="Home")
    full_address=models.TextField()
    latitude=models.FloatField(null=True,blank=True)
    longitude=models.FloatField(null=True,blank=True)
    is_default=models.BooleanField(default=False)
    def __str__(self): return f"{self.label}: {self.full_address}"

class Order(models.Model):
    STATUS=[
        ("placed","Order Placed"),("confirmed","Confirmed"),("preparing","Preparing"),
        ("ready","Ready for Pickup"),("assigned","Rider Assigned"),("picked_up","Picked Up"),
        ("out","Out for Delivery"),("delivered","Delivered"),("cancelled","Cancelled"),("rejected","Rejected")]
    customer=models.ForeignKey(User,on_delete=models.CASCADE,related_name="orders")
    restaurant=models.ForeignKey(Restaurant,on_delete=models.PROTECT,related_name="orders")
    address=models.ForeignKey(Address,on_delete=models.PROTECT)
    status=models.CharField(max_length=20,choices=STATUS,default="placed")
    payment_method=models.CharField(max_length=10,default="cod")
    subtotal=models.DecimalField(max_digits=10,decimal_places=2)
    delivery_fee=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    total=models.DecimalField(max_digits=10,decimal_places=2)
    rider=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="deliveries")
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self): return f"Order #{self.id}"

class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name="items")
    product=models.ForeignKey(Product,on_delete=models.PROTECT)
    quantity=models.PositiveIntegerField()
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
