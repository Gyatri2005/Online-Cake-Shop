from __future__ import annotations

import time
from django.conf import settings

def normalize_phone(phone: str) -> str:
    digits = "".join(ch for ch in str(phone) if ch.isdigit())
    if len(digits) == 10:
        digits = f"{settings.WHATSAPP_COUNTRY_CODE}{digits}"
    return digits


def send_whatsapp_message(to_phone: str, message: str) -> tuple[bool, str]:
    """
    Sends message via WhatsApp Web using pywhatkit.
    """
    if not getattr(settings, "WHATSAPP_ENABLED", False):
        return False, "WhatsApp is disabled in settings"

    target_phone = normalize_phone(to_phone)
    wait_seconds = getattr(settings, "WHATSAPP_BROWSER_WAIT_SECONDS", 15)

    try:
        # Lazy import to avoid pre-flight checks on startup
        import pywhatkit

        pywhatkit.sendwhatmsg_instantly(
            phone_no=f"+{target_phone}",
            message=message,
            wait_time=wait_seconds,
            tab_close=True,
            close_time=3,
        )
        time.sleep(2)
        return True, "Sent using pywhatkit (tab auto-closed)"
    except Exception as exc:
        return False, str(exc)
