from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.template.defaultfilters import slugify

from app.models import Category, Product


class Command(BaseCommand):
    help = "Seed starter cake categories and products."

    def handle(self, *args, **options):
        base_dir = Path(__file__).resolve().parents[3]
        image_dir = base_dir / "media" / "products"

        menu = [
            ("Birthday Cakes", "Chocolate Truffle Cake", "1 Kg", 899, "Rich dark chocolate with silky truffle frosting.", "cake_chocolate_truffle.jpg"),
            ("Birthday Cakes", "Vanilla Berry Cake", "1 Kg", 949, "Classic vanilla sponge layered with fresh berries.", "cake_vanilla_berry.jpg"),
            ("Wedding Cakes", "Royal White Wedding Cake", "2 Kg", 3499, "Elegant multi-layer fondant cake for grand celebrations.", "cake_royal_white.jpg"),
            ("Premium Collection", "Red Velvet Signature", "1 Kg", 1099, "Moist red velvet layers with cream cheese frosting.", "cake_red_velvet.jpg"),
            ("Premium Collection", "Blueberry Cheesecake", "1 Kg", 1299, "Creamy baked cheesecake topped with blueberry glaze.", "cake_blueberry_cheesecake.jpg"),
            ("Cupcakes", "Assorted Cupcake Box", "6 pcs", 599, "Chef's choice chocolate, vanilla and berry cupcakes.", "cake_cupcakes_box.jpg"),
        ]

        for category_name, name, weight, price, description, filename in menu:
            category, _ = Category.objects.get_or_create(
                slug=slugify(category_name),
                defaults={"name": category_name, "is_active": True},
            )

            product, created = Product.objects.get_or_create(
                slug=slugify(name),
                defaults={
                    "category": category,
                    "name": name,
                    "weight": weight,
                    "price": price,
                    "description": description,
                    "is_active": True,
                },
            )

            if product.category_id != category.id:
                product.category = category
                product.save(update_fields=["category"])

            image_path = image_dir / filename
            if image_path.exists() and (not product.image):
                with image_path.open("rb") as image_file:
                    product.image.save(filename, File(image_file), save=True)
                self.stdout.write(self.style.SUCCESS(f"Attached image: {filename} -> {name}"))

            if created:
                self.stdout.write(self.style.SUCCESS(f"Created product: {name}"))
            else:
                self.stdout.write(f"Exists: {name}")

        self.stdout.write(self.style.SUCCESS("Seed completed."))
