from django.contrib import admin
from .models import Profile,Restaurant,Category,Product,Address,Order,OrderItem
admin.site.register([Profile,Restaurant,Category,Product,Address,Order,OrderItem])
