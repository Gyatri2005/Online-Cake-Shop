from django import forms
from django.contrib.auth.models import User


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full Name")
    email = forms.EmailField(label="Email")
    phone = forms.CharField(max_length=15, label="Phone")
    password = forms.CharField(widget=forms.PasswordInput, min_length=8, label="Password")
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), label="Address")
    whatsapp_opt_in = forms.BooleanField(required=False, initial=True, label="Receive updates on WhatsApp")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                continue
            field.widget.attrs.update({"class": "form-control dark-input"})

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_phone(self):
        digits = "".join(ch for ch in self.cleaned_data["phone"] if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError("Please enter a valid mobile number.")
        return digits


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control dark-input"})


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full Name")
    phone = forms.CharField(max_length=15, label="Phone")
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), label="Delivery Address")
    payment_method = forms.ChoiceField(
        choices=[("COD", "Cash on Delivery (COD)"), ("STRIPE", "Online Payment (Stripe)")],
        widget=forms.RadioSelect,
        initial="COD",
        label="Payment Method"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.RadioSelect) or isinstance(field.widget, forms.CheckboxInput):
                continue
            field.widget.attrs.update({"class": "form-control dark-input"})

    def clean_phone(self):
        digits = "".join(ch for ch in self.cleaned_data["phone"] if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError("Please enter a valid mobile number.")
        return digits

class PasswordResetForm(forms.Form):
    email = forms.EmailField(label="Registered Email")
    new_password = forms.CharField(widget=forms.PasswordInput, min_length=8, label="New Password")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control dark-input"})

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not User.objects.filter(username=email).exists():
            raise forms.ValidationError("No account found with this email.")
        return email

from .models import Product
from django.utils.text import slugify

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'weight', 'price', 'description', 'image', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.CheckboxInput) and not isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({"class": "form-control dark-input"})
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({"class": "form-control bg-dark text-light"})

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            # Generate slug from name
            base_slug = slugify(instance.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            instance.slug = slug
        if commit:
            instance.save()
        return instance

