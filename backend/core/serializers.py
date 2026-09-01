from django.contrib.auth.models import User
from rest_framework import serializers
from .models import *

class UserSerializer(serializers.ModelSerializer):
    role=serializers.SerializerMethodField()
    class Meta:
        model=User
        fields=["id","username","first_name","last_name","email","role"]
    def get_role(self,obj): return getattr(getattr(obj,"profile",None),"role","customer")

class RegisterSerializer(serializers.Serializer):
    username=serializers.CharField(max_length=150)
    password=serializers.CharField(write_only=True,min_length=6)
    email=serializers.EmailField(required=False,allow_blank=True)
    first_name=serializers.CharField(required=False,allow_blank=True)
    def validate_username(self,value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Username is already taken.")
        return value
    def create(self,validated_data): return User.objects.create_user(**validated_data)

class CategorySerializer(serializers.ModelSerializer):
    class Meta: model=Category; fields=["id","name"]

class RestaurantSerializer(serializers.ModelSerializer):
    class Meta: model=Restaurant; fields=["id","owner","name","description","address","latitude","longitude","image","approved","is_open"]

class ProductSerializer(serializers.ModelSerializer):
    restaurant_name=serializers.CharField(source="restaurant.name",read_only=True)
    category_name=serializers.CharField(source="category.name",read_only=True)
    class Meta:
        model=Product
        fields=["id","restaurant","restaurant_name","category","category_name","name","description","price","image","available"]
        extra_kwargs={"restaurant":{"required":False}}

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model=Address
        fields=["id","label","full_address","latitude","longitude","is_default"]
        read_only_fields=["user"]

class OrderItemSerializer(serializers.ModelSerializer):
    product_name=serializers.CharField(source="product.name",read_only=True)
    line_total=serializers.SerializerMethodField()
    class Meta: model=OrderItem; fields=["id","product","product_name","quantity","unit_price","line_total"]
    def get_line_total(self,obj): return obj.unit_price*obj.quantity

class OrderSerializer(serializers.ModelSerializer):
    items=OrderItemSerializer(many=True,read_only=True)
    restaurant_name=serializers.CharField(source="restaurant.name",read_only=True)
    address_text=serializers.CharField(source="address.full_address",read_only=True)
    customer_name=serializers.CharField(source="customer.username",read_only=True)
    rider_name=serializers.CharField(source="rider.username",read_only=True)
    class Meta:
        model=Order
        fields=["id","customer","customer_name","restaurant","restaurant_name","address","address_text","status","payment_method","subtotal","delivery_fee","total","rider","rider_name","created_at","updated_at","items"]
