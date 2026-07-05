from django.apps import AppConfig
from django.db.models.signals import post_migrate

def create_hardcoded_admin(sender, **kwargs):
    from django.contrib.auth.models import User
    email = 'gayatrijadhav016@gmail.com'
    password = 'gayatri@016'
    
    # Check if the user exists, otherwise create it
    user, created = User.objects.get_or_create(username=email, email=email)
    user.set_password(password)
    user.is_staff = True
    user.is_superuser = True
    user.save()

class AppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'

    def ready(self):
        post_migrate.connect(create_hardcoded_admin, sender=self)
