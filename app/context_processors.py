from django.conf import settings


def common_context(request):
    cart_count = 0
    if request.user.is_authenticated:
        try:
            from app.models import CartItem

            cart_count = CartItem.objects.filter(user=request.user).count()
        except Exception:
            cart_count = 0

    return {
        "support_whatsapp_number": settings.WHATSAPP_SUPPORT_NUMBER,
        "shop_name": settings.SHOP_NAME,
        "shop_tagline": settings.SHOP_TAGLINE,
        "shop_support_email": settings.SHOP_SUPPORT_EMAIL,
        "shop_support_phone": settings.SHOP_SUPPORT_PHONE,
        "shop_address": settings.SHOP_ADDRESS,
        "cart_count": cart_count,
    }
