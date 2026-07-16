from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from .models import *
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from decimal import Decimal
import stripe 
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q, Value, CharField
from django.contrib.auth.models import User


# Create your views here.

def home(request) :
    clovolt_styles = ClovoltStyle.objects.all()
    home_products = HomeShop.objects.all() 

    context = {
        'clovolt_styles': clovolt_styles,
        'home_products': home_products,
    }
    return render(request, "home.html", context)


def about(request) :
    return render(request, "about.html")


def contact(request):
    if request.method == "POST":
        contact_name = request.POST.get("contact_name")
        contact_email = request.POST.get("contact_email")
        contact_message = request.POST.get("contact_message")

        if contact_name and contact_email and contact_message:
            Contact.objects.create(
                contact_name=contact_name,
                contact_email=contact_email,
                contact_message=contact_message
            )
            return JsonResponse({
                "status": "success",
                "message": "Thank you! Message sent!"
            })

        return JsonResponse({
            "status": "error",
            "message": "Please fill all fields!"
        }, status=400)

    return render(request, "contact.html")

def shop(request):
    sort_option = request.GET.get("sort", "")  
    products = Product.objects.all()

    if sort_option == "price_asc":
        products = products.order_by("price_product")
    elif sort_option == "price_desc":
        products = products.order_by("-price_product")
    else:
        products = products.order_by("name_product")  

    context = {
        "products": products,
        "sort_option": sort_option, 
    }
    return render(request, "shop.html", context)


def blog(request):
    blog = Blog.objects.all()

    context = {
        'blog': blog,
    }
    return render(request, "blog.html", context)



def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Passwords do not match")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken")
            return redirect("signup")

        user = User.objects.create_user(
            username=username,
            password=password
        )

        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect("home")

    return render(request, "signup.html")


def signin(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        
        if not User.objects.filter(username=username).exists():
            messages.error(request, "This account does not exist")
            return redirect("signin")

        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Incorrect password")
            return redirect("signin")

        login(request, user)
        messages.success(request, "Welcome back!")
        return redirect("home")

    return render(request, "signin.html")

def signout(request):
    logout(request)
    return redirect("home")

def cart(request):
   return render(request, "cart.html")

@login_required(login_url="signin")
def placeOrder(request):
    cart = get_cart(request)

    if not cart:
        return redirect("cart")

    items = []
    subtotal = Decimal("0")

    for product_id, data in cart.items():
        product = get_object_or_404(Product, id=product_id)
        total = product.price_product * data["qty"]

        items.append({
            "product": product,
            "qty": data["qty"],
            "total": total,
        })

        subtotal += total

    delivery = Decimal("2.00")

    promo = request.session.get("promo")
    discount_amount = Decimal("0")

    if promo:
        discount_amount = subtotal * Decimal(promo["discount"]) / Decimal("100")

    total = subtotal - discount_amount + delivery


    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            first_name=request.POST["first_name"],
            last_name=request.POST["last_name"],
            email=request.POST["email"],
            street=request.POST["street"],
            city=request.POST["city"],
            state=request.POST["state"],
            zipcode=request.POST["zipcode"],
            country=request.POST["country"],
            phone=request.POST["phone"],
            subtotal=subtotal,
            delivery=delivery,
            discount=discount_amount,
            promo_code=promo["code"] if promo else "",
            total=total,
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                price=item["product"].price_product,
                qty=item["qty"],
            )

        return redirect("stripe_checkout", order.id)
    
    context = {
        "items": items,
        "subtotal": subtotal,
        "delivery": delivery,
        "discount": discount_amount,
        "total": total,
    }

    return render(request, "placeOrder.html", context)



def product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, "product.html", {
        "product": product
    })

def search(request):
    query = request.GET.get("q", "").strip()

    results = Product.objects.none()

    if query:
        results = Product.objects.filter(
            Q(name_product__icontains=query) |
            Q(description__icontains=query) |
            Q(sku__icontains=query)
        ).order_by("name_product")

    paginator = Paginator(results, 9)   # 9 per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "search_results.html", {
        "query": query,
        "results": page_obj,
    })

def get_cart(request):
    return request.session.setdefault("cart", {})


def save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def add_to_cart(request, product_id):
    if not request.user.is_authenticated:
        messages.error(request, "Please sign in to add items to cart")
        return redirect("signin")

    product = get_object_or_404(Product, id=product_id)
    qty = int(request.POST.get("quantity", 1))

    cart = get_cart(request)

    if str(product_id) in cart:
        cart[str(product_id)]["qty"] += qty
    else:
        cart[str(product_id)] = {"qty": qty}

    save_cart(request, cart)
    messages.success(request, f"{product.name_product} added to cart")
    return redirect("cart")


def cart_view(request):
    cart = get_cart(request)
    items = []
    subtotal = Decimal("0")

    for product_id, data in cart.items():
        product = Product.objects.get(id=product_id)
        total = product.price_product * data["qty"]

        items.append({
            "product": product,
            "qty": data["qty"],
            "total": total
        })

        subtotal += total

    delivery = Decimal("2.00")
    discount_amount = Decimal("0")

    promo = request.session.get("promo")
    if promo:
        discount_amount = subtotal * Decimal(promo["discount"]) / Decimal("100")

    total = subtotal - discount_amount + delivery

    return render(request, "cart.html", {
        "items": items,
        "subtotal": subtotal,
        "delivery": delivery,
        "discount": discount_amount,
        "total": total,
    })




def update_cart(request, product_id):
    cart = get_cart(request)
    qty = int(request.POST.get("quantity", 1))

    if qty <= 0:
        cart.pop(str(product_id), None)
    else:
        cart[str(product_id)]["qty"] = qty

    save_cart(request, cart)
    return redirect("cart")


def remove_from_cart(request, product_id):
    cart = get_cart(request)
    cart.pop(str(product_id), None)
    save_cart(request, cart)
    return redirect("cart")

@login_required(login_url="signin")
def profile (request):
   orders = Order.objects.filter(user=request.user).order_by("-id")
   
   context = {
       "orders": orders,
       "username": request.user.username
   }
   return render(request, "profile.html", context)

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required(login_url="signin")
def stripe_checkout(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": int(order.total * 100),
                    "product_data": {
                        "name": f"Order #{order.id}",
                    },
                },
                "quantity": 1,
            }
        ],
        mode="payment",
        success_url=request.build_absolute_uri(
            reverse("payment_success", args=[order.id])
        ),
        cancel_url=request.build_absolute_uri("/cart/"),
    )

    order.stripe_payment_intent = session.payment_intent
    order.save()

    return redirect(session.url)




def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.paid = True
    order.save()

    request.session["cart"] = {}

    return render(request, "payment_success.html", {"order": order})

@login_required(login_url="signin")
def apply_promo(request):
    if request.method == "POST":
        code = request.POST.get("promo_code", "").strip().lower()

        if code == "clovolt":
            request.session["promo"] = {
                "code": "CLOVOLT",
                "discount": 15  
            }
            messages.success(request, "Promo code applied! 15% discount ")
        else:
            request.session.pop("promo", None)
            messages.error(request, "Invalid promo code")

    return redirect("cart")


def privacy_policy(request):
    return render(request, "privacy_policy.html")

def faq_view(request):
    return render(request, "faq.html")

def individual_blog(request, blog_id):
    
    blog = get_object_or_404(Blog, id=blog_id)
    
    
    recent_blogs = Blog.objects.exclude(id=blog_id).order_by('-id')[:3]
    
    context = {
        'blog': blog,
        'recent_blogs': recent_blogs,
    }
    return render(request, "individual_blog.html", context)

