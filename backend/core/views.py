from decimal import Decimal
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count,Sum
from rest_framework import permissions
from rest_framework.decorators import api_view,permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import *
from .serializers import *

def auth_tokens(user):
    refresh=RefreshToken.for_user(user)
    return {"access":str(refresh.access_token),"refresh":str(refresh)}

def role(user):
    return getattr(getattr(user,"profile",None),"role","customer")

def require_role(user,roles):
    return user.is_authenticated and (user.is_staff or role(user) in roles)

@api_view(["POST"])
def register(request):
    s=RegisterSerializer(data=request.data); s.is_valid(raise_exception=True)
    user=s.save(); Profile.objects.create(user=user,role="customer")
    return Response({"user":UserSerializer(user).data,**auth_tokens(user)},status=201)

@api_view(["POST"])
def login(request):
    user=authenticate(username=request.data.get("username",""),password=request.data.get("password",""))
    if not user: return Response({"detail":"Invalid username or password."},status=401)
    Profile.objects.get_or_create(user=user,defaults={"role":"customer"})
    return Response({"user":UserSerializer(user).data,**auth_tokens(user)})

@api_view(["GET"])
def me(request):
    if not request.user.is_authenticated: return Response({"detail":"Authentication required."},status=401)
    Profile.objects.get_or_create(user=request.user,defaults={"role":"customer"})
    return Response(UserSerializer(request.user).data)

@api_view(["GET"])
def restaurants(request):
    qs=Restaurant.objects.filter(approved=True).order_by("name")
    if request.GET.get("open")=="1": qs=qs.filter(is_open=True)
    return Response(RestaurantSerializer(qs,many=True).data)

@api_view(["GET"])
def restaurant_products(request,pk):
    qs=Product.objects.filter(restaurant_id=pk).select_related("category","restaurant")
    if not request.user.is_staff and request.GET.get("all")!="1": qs=qs.filter(available=True)
    if request.user.is_authenticated and role(request.user)=="restaurant":
        try:
            if request.user.restaurant.id==pk: pass
            else: qs=qs.filter(available=True)
        except Restaurant.DoesNotExist: qs=qs.filter(available=True)
    return Response(ProductSerializer(qs,many=True).data)

@api_view(["GET"])
def categories(request):
    return Response(CategorySerializer(Category.objects.all().order_by("name"),many=True).data)

@api_view(["GET"])
def search(request):
    q=request.GET.get("q","").strip()
    qs=Product.objects.filter(available=True).select_related("restaurant","category")
    if q: qs=qs.filter(name__icontains=q)
    return Response(ProductSerializer(qs[:100],many=True).data)

@api_view(["GET","POST"])
@permission_classes([permissions.IsAuthenticated])
def addresses(request):
    if request.method=="GET": return Response(AddressSerializer(request.user.addresses.all().order_by("-is_default","-id"),many=True).data)
    s=AddressSerializer(data=request.data); s.is_valid(raise_exception=True)
    obj=s.save(user=request.user)
    if obj.is_default: request.user.addresses.exclude(id=obj.id).update(is_default=False)
    return Response(AddressSerializer(obj).data,status=201)

@api_view(["DELETE"])
@permission_classes([permissions.IsAuthenticated])
def address_detail(request,pk):
    try: obj=request.user.addresses.get(pk=pk)
    except Address.DoesNotExist: return Response(status=404)
    obj.delete(); return Response(status=204)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def place_order(request):
    items=request.data.get("items") or []; address_id=request.data.get("address_id")
    if not items: return Response({"detail":"Cart is empty."},status=400)
    try: address=request.user.addresses.get(pk=address_id)
    except Address.DoesNotExist: return Response({"detail":"Address not found."},status=400)
    normalized=[]
    try:
        for x in items: normalized.append((int(x["product_id"]),int(x.get("quantity",1))))
    except (KeyError,TypeError,ValueError): return Response({"detail":"Invalid cart data."},status=400)
    if any(q<1 or q>99 for _,q in normalized): return Response({"detail":"Invalid quantity."},status=400)
    products={p.id:p for p in Product.objects.filter(id__in=[pid for pid,_ in normalized],available=True)}
    if len(products)!=len(set(pid for pid,_ in normalized)): return Response({"detail":"One or more products are unavailable."},status=400)
    restaurant_ids={products[pid].restaurant_id for pid,_ in normalized}
    if len(restaurant_ids)!=1: return Response({"detail":"Cart must contain products from one restaurant."},status=400)
    subtotal=sum((products[pid].price*q for pid,q in normalized),Decimal("0")); fee=Decimal("40") if subtotal<Decimal("300") else Decimal("0")
    with transaction.atomic():
        order=Order.objects.create(customer=request.user,restaurant_id=next(iter(restaurant_ids)),address=address,subtotal=subtotal,delivery_fee=fee,total=subtotal+fee,payment_method="cod")
        for pid,q in normalized:
            p=products[pid]; OrderItem.objects.create(order=order,product=p,quantity=q,unit_price=p.price)
    return Response(OrderSerializer(order).data,status=201)

@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def my_orders(request):
    qs=Order.objects.filter(customer=request.user).prefetch_related("items").order_by("-created_at")
    return Response(OrderSerializer(qs,many=True).data)

@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def order_detail(request,pk):
    if role(request.user)=="restaurant":
        obj=Order.objects.filter(pk=pk,restaurant__owner=request.user).first()
    elif role(request.user)=="rider":
        obj=Order.objects.filter(pk=pk,rider=request.user).first()
    elif request.user.is_staff or role(request.user)=="admin":
        obj=Order.objects.filter(pk=pk).first()
    else:
        obj=Order.objects.filter(pk=pk,customer=request.user).first()
    if not obj: return Response(status=404)
    return Response(OrderSerializer(obj).data)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def cancel_order(request,pk):
    obj=Order.objects.filter(pk=pk,customer=request.user).first()
    if not obj: return Response(status=404)
    if obj.status not in ["placed","confirmed"]: return Response({"detail":"This order can no longer be cancelled."},status=400)
    obj.status="cancelled"; obj.save(); return Response(OrderSerializer(obj).data)

# -------- Restaurant dashboard --------
@api_view(["GET","PATCH"])
@permission_classes([permissions.IsAuthenticated])
def my_restaurant(request):
    if not require_role(request.user,["restaurant"]): return Response({"detail":"Restaurant access required."},status=403)
    obj=getattr(request.user,"restaurant",None)
    if not obj: return Response({"detail":"Restaurant profile not found."},status=404)
    if request.method=="GET": return Response(RestaurantSerializer(obj).data)
    s=RestaurantSerializer(obj,data={k:v for k,v in request.data.items() if k in {"name","description","address","latitude","longitude","is_open"}},partial=True); s.is_valid(raise_exception=True); s.save()
    return Response(s.data)

@api_view(["GET","POST"])
@permission_classes([permissions.IsAuthenticated])
def restaurant_products_manage(request):
    if not require_role(request.user,["restaurant"]): return Response({"detail":"Restaurant access required."},status=403)
    r=getattr(request.user,"restaurant",None)
    if not r: return Response({"detail":"Restaurant profile not found."},status=404)
    if request.method=="GET":
        return Response(ProductSerializer(Product.objects.filter(restaurant=r).select_related("category"),many=True).data)
    data=request.data.copy(); data["restaurant"]=r.id
    s=ProductSerializer(data=data); s.is_valid(raise_exception=True); obj=s.save(restaurant=r)
    return Response(ProductSerializer(obj).data,status=201)

@api_view(["PATCH","DELETE"])
@permission_classes([permissions.IsAuthenticated])
def restaurant_product_detail(request,pk):
    if not require_role(request.user,["restaurant"]): return Response({"detail":"Restaurant access required."},status=403)
    r=getattr(request.user,"restaurant",None); obj=Product.objects.filter(pk=pk,restaurant=r).first()
    if not obj: return Response(status=404)
    if request.method=="DELETE": obj.delete(); return Response(status=204)
    s=ProductSerializer(obj,data=request.data,partial=True); s.is_valid(raise_exception=True); s.save(); return Response(s.data)

@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def restaurant_orders(request):
    if not require_role(request.user,["restaurant"]): return Response({"detail":"Restaurant access required."},status=403)
    r=getattr(request.user,"restaurant",None)
    qs=Order.objects.filter(restaurant=r).prefetch_related("items").order_by("-created_at")
    return Response(OrderSerializer(qs,many=True).data)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def restaurant_order_status(request,pk):
    if not require_role(request.user,["restaurant"]): return Response({"detail":"Restaurant access required."},status=403)
    r=getattr(request.user,"restaurant",None); obj=Order.objects.filter(pk=pk,restaurant=r).first()
    if not obj:return Response(status=404)
    new=request.data.get("status")
    allowed={"placed":{"confirmed","rejected","cancelled"},"confirmed":{"preparing","cancelled"},"preparing":{"ready"}}
    if new not in allowed.get(obj.status,set()): return Response({"detail":f"Cannot change {obj.status} to {new}."},status=400)
    obj.status=new; obj.save()
    return Response(OrderSerializer(obj).data)

# -------- Rider dashboard --------
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def rider_orders(request):
    if not require_role(request.user,["rider"]): return Response({"detail":"Rider access required."},status=403)
    qs=Order.objects.filter(rider=request.user).prefetch_related("items").order_by("-updated_at")
    return Response(OrderSerializer(qs,many=True).data)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def rider_available_orders(request):
    if not require_role(request.user,["rider"]): return Response({"detail":"Rider access required."},status=403)
    qs=Order.objects.filter(status="ready",rider__isnull=True).select_related("restaurant","address").order_by("created_at")[:50]
    return Response(OrderSerializer(qs,many=True).data)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def rider_accept(request,pk):
    if not require_role(request.user,["rider"]): return Response({"detail":"Rider access required."},status=403)
    with transaction.atomic():
        obj=Order.objects.select_for_update().filter(pk=pk).first()
        if not obj: return Response(status=404)
        if obj.status!="ready" or obj.rider_id: return Response({"detail":"Order is no longer available."},status=400)
        obj.rider=request.user; obj.status="assigned"; obj.save()
    return Response(OrderSerializer(obj).data)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def rider_status(request,pk):
    if not require_role(request.user,["rider"]): return Response({"detail":"Rider access required."},status=403)
    obj=Order.objects.filter(pk=pk,rider=request.user).first()
    if not obj:return Response(status=404)
    new=request.data.get("status")
    allowed={"assigned":{"picked_up"},"picked_up":{"out"},"out":{"delivered"}}
    if new not in allowed.get(obj.status,set()): return Response({"detail":f"Cannot change {obj.status} to {new}."},status=400)
    obj.status=new; obj.save()
    return Response(OrderSerializer(obj).data)

# -------- Admin dashboard --------
@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def admin_dashboard(request):
    return Response({
        "users":User.objects.count(),
        "restaurants":Restaurant.objects.count(),
        "products":Product.objects.count(),
        "orders":Order.objects.count(),
        "pending_orders":Order.objects.filter(status__in=["placed","confirmed","preparing","ready"]).count(),
        "delivered_orders":Order.objects.filter(status="delivered").count(),
        "revenue":Order.objects.filter(status="delivered").aggregate(total=Sum("total"))["total"] or 0,
        "customers":Profile.objects.filter(role="customer").count(),
        "riders":Profile.objects.filter(role="rider").count(),
    })

@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def admin_users(request):
    return Response(UserSerializer(User.objects.all().order_by("-date_joined"),many=True).data)

@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def admin_restaurants(request):
    return Response(RestaurantSerializer(Restaurant.objects.select_related("owner").all().order_by("-created_at"),many=True).data)

@api_view(["POST"])
@permission_classes([permissions.IsAdminUser])
def admin_restaurant_approval(request,pk):
    obj=Restaurant.objects.filter(pk=pk).first()
    if not obj:return Response(status=404)
    obj.approved=bool(request.data.get("approved",True)); obj.save()
    return Response(RestaurantSerializer(obj).data)

@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def admin_orders(request):
    qs=Order.objects.select_related("restaurant","customer","rider","address").prefetch_related("items").order_by("-created_at")
    return Response(OrderSerializer(qs,many=True).data)

@api_view(["POST"])
@permission_classes([permissions.IsAdminUser])
def admin_assign_rider(request,pk):
    obj=Order.objects.filter(pk=pk).first()
    if not obj:return Response(status=404)
    rider=User.objects.filter(pk=request.data.get("rider_id"),profile__role="rider").first()
    if not rider:return Response({"detail":"Rider not found."},status=400)
    obj.rider=rider; obj.status="assigned"; obj.save()
    return Response(OrderSerializer(obj).data)

@api_view(["POST"])
@permission_classes([permissions.IsAdminUser])
def admin_order_status(request,pk):
    obj=Order.objects.filter(pk=pk).first()
    if not obj:return Response(status=404)
    new=request.data.get("status")
    valid={x[0] for x in Order.STATUS}
    if new not in valid:return Response({"detail":"Invalid status."},status=400)
    obj.status=new; obj.save(); return Response(OrderSerializer(obj).data)

@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def admin_riders(request):
    qs=User.objects.filter(profile__role="rider").order_by("username")
    return Response(UserSerializer(qs,many=True).data)
