"""
WSGI config for heaven_candles project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'heaven_candles.settings')

application = get_wsgi_application()