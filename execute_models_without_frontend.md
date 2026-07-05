# Execute Django Models via Commands

To interact with and execute your Django models directly from the terminal without creating any script files or starting the frontend web server, use the Django shell.

### 1. Open the Interactive Shell
This is an interactive Python prompt where all your Django project settings and database connections are loaded automatically.
```bash
python manage.py shell
```
*Once inside the shell, you can import and test your models:*
```python
from app.models import Product, Category
Product.objects.all()
```

---

### 2. Run a Command Directly (One-Liner)
If you want to execute a model command directly from the terminal prompt without entering the interactive shell, you can use the `-c` flag.
```bash
python manage.py shell -c "from app.models import Product; print(Product.objects.count())"
```

---

### 3. Using IPython / Plus (Optional but Better)
If you have `ipython` or `django-extensions` installed, you can get a much better interactive shell.
```bash
# Standard improved shell (if IPython or bpython is installed)
python manage.py shell -i ipython
```
