import os
import django
from decouple import config

print("Loading config...")
try:
    print(f"Secret: {config('SECRET_KEY')}")
    print(f"DB: {config('DB_NAME')}")
except Exception as e:
    print(f"Decouple Error: {e}")

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
try:
    django.setup()
    print("Django Setup Success")
except Exception as e:
    print(f"Django Setup Error: {e}")
