from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Category,Restaurant,Product,Profile

class Command(BaseCommand):
    def user(self,username,password,role,first=""):
        u,_=User.objects.get_or_create(username=username)
        u.set_password(password); u.first_name=first; u.is_staff=(role=="admin"); u.is_superuser=(role=="admin"); u.save()
        Profile.objects.update_or_create(user=u,defaults={"role":role})
        return u
    def handle(self,*args,**kwargs):
        cats={}
        for n in ["Biryani","Pizza","Burgers","Desserts","Indian"]:
            cats[n],_=Category.objects.get_or_create(name=n)
        admin=self.user("admin","admin12345","admin","Admin")
        customer=self.user("demo","demo12345","customer","Demo")
        rest_user=self.user("restaurant1","demo12345","restaurant","Restaurant")
        rider=self.user("rider1","demo12345","rider","Rider")
        restaurants=[
            (rest_user,"Hyderabad Kitchen","Authentic Indian meals","Banjara Hills, Hyderabad",[("Chicken Biryani",199,"Biryani"),("Paneer Biryani",169,"Biryani"),("Gulab Jamun",79,"Desserts")]),
        ]
        for owner,name,desc,address,items in restaurants:
            r,_=Restaurant.objects.update_or_create(owner=owner,defaults={"name":name,"description":desc,"address":address,"approved":True,"is_open":True})
            for n,p,c in items:
                Product.objects.get_or_create(restaurant=r,name=n,defaults={"price":p,"category":cats[c],"description":f"Freshly prepared {n.lower()}."})
        other=[("City Pizza","Fresh oven-baked pizzas","Madhapur, Hyderabad",[("Margherita Pizza",199,"Pizza"),("Farmhouse Pizza",249,"Pizza")]),
               ("Burger House","Classic burgers and fries","Kondapur, Hyderabad",[("Classic Burger",149,"Burgers"),("Cheese Burger",179,"Burgers")])]
        for name,desc,address,items in other:
            r,_=Restaurant.objects.get_or_create(name=name,defaults={"description":desc,"address":address,"approved":True,"is_open":True})
            for n,p,c in items:
                Product.objects.get_or_create(restaurant=r,name=n,defaults={"price":p,"category":cats[c],"description":f"Freshly prepared {n.lower()}."})
        self.stdout.write(self.style.SUCCESS("Demo data ready: demo/demo12345, restaurant1/demo12345, rider1/demo12345, admin/admin12345"))
