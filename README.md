# FreeDelivery

A free-only food delivery platform inspired by the public feature set of Yummix, implemented independently.

## Included
- Customer registration/login with JWT
- Restaurants and menus
- Search and cart
- Address management
- Cash on Delivery
- Order lifecycle and tracking
- Restaurant dashboard
- Restaurant product CRUD
- Restaurant order management
- Rider dashboard
- Rider delivery workflow
- Admin dashboard
- User/restaurant/product/order management
- Django admin
- SQLite
- Local image storage
- Docker Compose

No Stripe, Razorpay, Cloudinary, Firebase, SMS, Redis or paid API keys are required.

## Run

```bash
cp .env.example .env
docker compose -f compose-fixed.yml up --build
```

Open:
- Customer app: http://YOUR_EC2_IP:5173
- API: http://YOUR_EC2_IP:8000/api/
- Django admin: http://YOUR_EC2_IP:8000/admin/

## Demo accounts

Customer:
`demo / demo12345`

Restaurant:
`restaurant1 / demo12345`

Rider:
`rider1 / demo12345`

Admin:
`admin / admin12345`

The seed command creates demo restaurants/products and role-based demo accounts.

## EC2

Make sure inbound TCP ports 5173 and 8000 are allowed while testing. For production, put the application behind Nginx and expose only HTTP/HTTPS.
