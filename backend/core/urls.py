from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views
urlpatterns=[
path("auth/register/",views.register),path("auth/login/",views.login),path("auth/me/",views.me),path("auth/refresh/",TokenRefreshView.as_view()),
path("restaurants/",views.restaurants),path("restaurants/<int:pk>/products/",views.restaurant_products),path("categories/",views.categories),path("search/",views.search),
path("addresses/",views.addresses),path("addresses/<int:pk>/",views.address_detail),
path("orders/",views.my_orders),path("orders/place/",views.place_order),path("orders/<int:pk>/",views.order_detail),path("orders/<int:pk>/cancel/",views.cancel_order),
path("restaurant/me/",views.my_restaurant),path("restaurant/products/",views.restaurant_products_manage),path("restaurant/products/<int:pk>/",views.restaurant_product_detail),path("restaurant/orders/",views.restaurant_orders),path("restaurant/orders/<int:pk>/status/",views.restaurant_order_status),
path("rider/orders/",views.rider_orders),path("rider/available/",views.rider_available_orders),path("rider/orders/<int:pk>/accept/",views.rider_accept),path("rider/orders/<int:pk>/status/",views.rider_status),
path("admin/dashboard/",views.admin_dashboard),path("admin/users/",views.admin_users),path("admin/restaurants/",views.admin_restaurants),path("admin/restaurants/<int:pk>/approval/",views.admin_restaurant_approval),path("admin/orders/",views.admin_orders),path("admin/orders/<int:pk>/assign-rider/",views.admin_assign_rider),path("admin/orders/<int:pk>/status/",views.admin_order_status),path("admin/riders/",views.admin_riders)
]
