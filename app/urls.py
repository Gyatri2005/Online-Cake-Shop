from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    
    # Frontend Admin URLs for Products
    path("product/add/", views.add_product, name="add_product"),
    path("product/<slug:slug>/edit/", views.edit_product, name="edit_product"),
    path("product/<slug:slug>/delete/", views.delete_product, name="delete_product"),

    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("password-reset/", views.password_reset_view, name="password_reset"),
    path("logout/", views.logout_view, name="logout"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<slug:slug>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:item_id>/", views.remove_cart, name="remove_cart"),
    path("checkout/", views.checkout_view, name="checkout"),
    path("order-success/<int:order_id>/", views.order_success, name="order_success"),
    path("payment-cancelled/<int:order_id>/", views.payment_cancelled, name="payment_cancelled"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("admin/order-status/<int:order_id>/", views.update_order_status, name="update_order_status"),
]
