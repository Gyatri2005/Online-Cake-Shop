# Cake Atelier (Django)

Professional modern cake shop starter with:
- Registration/Login
- Product catalog + cart
- COD checkout + order history
- WhatsApp event integration module (`pywhatkit`)
- Pixabay cake images preloaded

## Run

```bash
python manage.py migrate
python manage.py seed_cakes
python manage.py runserver
```

Open: `http://127.0.0.1:8000/`

## WhatsApp Setup

Edit `project/settings.py`:

```python
WHATSAPP_ENABLED = True
WHATSAPP_SENDER_NUMBER = '91XXXXXXXXXX'
WHATSAPP_SUPPORT_NUMBER = '91XXXXXXXXXX'
WHATSAPP_BROWSER_WAIT_SECONDS = 15
```

Important:
- `pywhatkit` works through WhatsApp Web automation.
- Keep browser available and logged in with your business WhatsApp number.

## Admin

Create admin user:

```bash
python manage.py createsuperuser
```

Admin URL: `http://127.0.0.1:8000/admin/`
