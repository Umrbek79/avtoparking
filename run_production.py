#!/usr/bin/env python
"""
Script to run Django server with production settings.
This script helps avoid the Cross-Origin-Opener-Policy header issue.
"""
import os
import sys
import django
from django.core.management import execute_from_command_line


def main():
    """Run Django with production settings."""
    
    # Set environment variables for production
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
    
    # Set USE_HTTPS to False to disable HTTPS-dependent headers
    os.environ.setdefault('USE_HTTPS', 'False')
    
    # Set production secret key (you should change this in production)
    os.environ.setdefault('DJANGO_SECRET_KEY', 'django-insecure-cbvfg7+v7_cqq4vu5@kb1@f8ce+c2^)8oyhzwda=2uz(czuf=5')
    
    # Initialize Django
    django.setup()
    
    # Run the server
    if len(sys.argv) == 1:
        # Default to runserver if no command provided
        sys.argv = ['manage.py', 'runserver', '0.0.0.0:8000']
    
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main() 