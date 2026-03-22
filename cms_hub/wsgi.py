"""
WSGI config for cms_hub project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cms_hub.settings')

application = get_wsgi_application()
