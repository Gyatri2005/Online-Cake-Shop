from decimal import Decimal

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import CheckoutForm, LoginForm, RegisterForm, PasswordResetForm, ProductForm
from .models import CartItem, Category, CustomerProfile, Order, OrderItem, Product, WhatsAppLog
from .services.notification_service import send_event_whatsapp

stripe.api_key = settings.STRIPE_SECRET_KEY

def home(request):
    category_param = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()

    products = Product.objects.filter(is_active=True, category__is_active=True).select_related("category")
    categories = Category.objects.filter(is_active=True)

    selected_category = ""
    if category_param:
        selected_category = category_param
        if category_param.isdigit():
            products = products.filter(category_id=int(category_param))
        else:
            # Primary filter by slug; fallback to name so existing manual data also works.
            filtered = products.filter(category__slug=category_param)
            if filtered.exists():
                products = filtered
            else:
                products = products.filter(category__name__iexact=category_param)

    if query:
        products = products.filter(name__icontains=query)

    return render(
        request,
        "app/home.html",
        {
            "products": products,
            "categories": categories,
            "selected_category": selected_category,
            "query": query,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "app/product_detail.html", {"product": product})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            full_name = form.cleaned_data["full_name"].strip()
            first_name = full_name.split()[0] if full_name else "Customer"

            user = User.objects.create_user(
                username=email,
                email=email,
                password=form.cleaned_data["password"],
                first_name=first_name,
            )
            profile = CustomerProfile.objects.create(
                user=user,
                phone=form.cleaned_data["phone"],
                address=form.cleaned_data["address"],
                whatsapp_opt_in=form.cleaned_data["whatsapp_opt_in"],
            )

            if profile.whatsapp_opt_in:
                message = f"Hi {first_name}, welcome to Cake Shop. Your registration is successful."
                send_event_whatsapp(
                    user=user,
                    phone=profile.phone,
                    event_type=WhatsAppLog.EVENT_REGISTRATION,
                    message=message,
                )

            messages.success(request, "Registration successful. Please login.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "app/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            password = form.cleaned_data["password"]
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "Welcome back.")
                return redirect("home")
            messages.error(request, "Invalid email or password.")
    else:
        form = LoginForm()

    return render(request, "app/login.html", {"form": form})


def password_reset_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            new_password = form.cleaned_data["new_password"]
            
            user = User.objects.get(username=email)
            user.set_password(new_password)
            user.save()
            
            messages.success(request, "Your password has been reset successfully. Please login with your new password.")
            return redirect("login")
    else:
        form = PasswordResetForm()

    return render(request, "app/password_reset.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "You are logged out.")
    return redirect("home")


@login_required
def add_to_cart(request, slug):
    if request.method != "POST":
        return redirect("home")

    product = get_object_or_404(Product, slug=slug, is_active=True)
    qty = int(request.POST.get("quantity", "1"))
    qty = max(1, qty)

    item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if created:
        item.quantity = qty
    else:
        item.quantity += qty
    item.save()

    messages.success(request, f"{product.name} added to cart.")
    return redirect("cart")


@login_required
def cart_view(request):
    items = CartItem.objects.filter(user=request.user).select_related("product")
    total = sum(item.subtotal for item in items)
    return render(request, "app/cart.html", {"items": items, "total": total})


@login_required
def update_cart(request, item_id):
    if request.method != "POST":
        return redirect("cart")

    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    qty = int(request.POST.get("quantity", "1"))
    if qty <= 0:
        item.delete()
    else:
        item.quantity = qty
        item.save()
    return redirect("cart")


@login_required
def remove_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    messages.info(request, "Item removed from cart.")
    return redirect("cart")


@login_required
def checkout_view(request):
    items = CartItem.objects.filter(user=request.user).select_related("product")
    if not items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("home")

    total = sum(item.subtotal for item in items)
    profile = CustomerProfile.objects.filter(user=request.user).first()

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            payment_method = form.cleaned_data["payment_method"]
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    full_name=form.cleaned_data["full_name"],
                    phone=form.cleaned_data["phone"],
                    address=form.cleaned_data["address"],
                    total_amount=Decimal(total),
                    status=Order.STATUS_PLACED,
                    payment_mode=payment_method,
                )

                line_items = []
                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        unit_price=item.product.price,
                        line_total=item.subtotal,
                    )
                    if payment_method == "STRIPE":
                        line_items.append({
                            'price_data': {
                                'currency': 'inr',
                                'product_data': {
                                    'name': item.product.name,
                                },
                                'unit_amount': int(item.product.price * 100),
                            },
                            'quantity': item.quantity,
                        })

                if payment_method == "STRIPE":
                    session = stripe.checkout.Session.create(
                        payment_method_types=['card'],
                        line_items=line_items,
                        mode='payment',
                        success_url=request.build_absolute_uri(reverse('order_success', args=[order.id])) + "?session_id={CHECKOUT_SESSION_ID}",
                        cancel_url=request.build_absolute_uri(reverse('payment_cancelled', args=[order.id])),
                        client_reference_id=str(order.id)
                    )
                    order.stripe_session_id = session.id
                    order.save()
                    items.delete()
                    return redirect(session.url)

                items.delete()

            if profile and profile.whatsapp_opt_in:
                message = (
                    f"Hi {request.user.first_name or 'Customer'}, your order #{order.id} is placed. "
                    f"Total amount: Rs {order.total_amount}. Thank you for ordering with Cake Shop."
                )
                send_event_whatsapp(
                    user=request.user,
                    phone=order.phone,
                    event_type=WhatsAppLog.EVENT_ORDER_PLACED,
                    message=message,
                    order=order,
                )

            return redirect("order_success", order_id=order.id)
    else:
        initial_data = {}
        if profile:
            initial_data = {
                "full_name": request.user.first_name,
                "phone": profile.phone,
                "address": profile.address,
            }
        form = CheckoutForm(initial=initial_data)

    return render(request, "app/checkout.html", {"items": items, "total": total, "form": form})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    session_id = request.GET.get('session_id')
    if session_id and order.stripe_session_id == session_id:
        try:
            session = stripe.checkout.Session.retrieve(session_id)
            if session.payment_status == 'paid' and order.payment_status != 'COMPLETED':
                order.payment_status = 'COMPLETED'
                order.save(update_fields=['payment_status'])
        except stripe.error.StripeError as e:
            messages.error(request, f"Payment verification error: {e}")
            
    return render(request, "app/order_success.html", {"order": order})

@login_required
def payment_cancelled(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.status = Order.STATUS_CANCELLED
    order.payment_status = 'CANCELLED'
    order.save()
    messages.warning(request, "Your payment was cancelled.")
    return render(request, "app/payment_cancelled.html", {"order": order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return render(request, "app/my_orders.html", {"orders": orders})


@login_required
def update_order_status(request, order_id):
    if not request.user.is_staff:
        messages.error(request, "You do not have permission to update order status.")
        return redirect("home")

    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        valid_statuses = {choice[0] for choice in Order.STATUS_CHOICES}
        if new_status in valid_statuses:
            order.status = new_status
            order.save(update_fields=["status"])

            profile = CustomerProfile.objects.filter(user=order.user).first()
            if profile and profile.whatsapp_opt_in:
                status_label = dict(Order.STATUS_CHOICES).get(order.status, order.status)
                message = f"Order #{order.id} update: {status_label}."
                send_event_whatsapp(
                    user=order.user,
                    phone=order.phone,
                    event_type=WhatsAppLog.EVENT_ORDER_STATUS,
                    message=message,
                    order=order,
                )

            messages.success(request, f"Order #{order.id} status updated.")
    return redirect("admin:app_order_changelist")

@user_passes_test(lambda u: u.is_superuser)
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Cake added successfully.")
            return redirect("home")
    else:
        form = ProductForm()
    return render(request, "app/product_form.html", {"form": form, "title": "Add New Cake"})

@user_passes_test(lambda u: u.is_superuser)
def edit_product(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Cake updated successfully.")
            return redirect("product_detail", slug=product.slug)
    else:
        form = ProductForm(instance=product)
    return render(request, "app/product_form.html", {"form": form, "title": "Edit Cake", "product": product})

@user_passes_test(lambda u: u.is_superuser)
def delete_product(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Cake deleted successfully.")
        return redirect("home")
    return render(request, "app/product_confirm_delete.html", {"product": product})
