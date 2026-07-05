from app.models import WhatsAppLog
from app.services.whatsapp_service import send_whatsapp_message


def send_event_whatsapp(*, user, phone: str, event_type: str, message: str, order=None) -> bool:
    ok, response = send_whatsapp_message(phone, message)

    WhatsAppLog.objects.create(
        user=user,
        order=order,
        event_type=event_type,
        phone=phone,
        message=message,
        status="SENT" if ok else "FAILED",
        provider_response=response,
    )
    return ok
