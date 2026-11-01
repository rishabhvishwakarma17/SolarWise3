# ASGI config for solarwise project
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'solarwise.settings')
application = get_asgi_application()
