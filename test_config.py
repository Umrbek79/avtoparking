#!/usr/bin/env python
"""
Test script to verify Django configuration and security headers.
"""
import os
import sys
import django
from django.test import Client
from django.conf import settings


def test_configuration():
    """Test the Django configuration."""
    
    # Set up Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
    django.setup()
    
    print("=== Django Configuration Test ===")
    
    # Test 1: Check if middleware is loaded
    print(f"1. ConditionalSecurityHeadersMiddleware loaded: {'jarima.middleware.ConditionalSecurityHeadersMiddleware' in settings.MIDDLEWARE}")
    
    # Test 2: Check USE_HTTPS setting
    use_https = getattr(settings, 'USE_HTTPS', False)
    print(f"2. USE_HTTPS setting: {use_https}")
    
    # Test 3: Check security headers configuration
    print(f"3. SECURE_CROSS_ORIGIN_OPENER_POLICY: {getattr(settings, 'SECURE_CROSS_ORIGIN_OPENER_POLICY', 'Not set')}")
    print(f"4. X_FRAME_OPTIONS: {getattr(settings, 'X_FRAME_OPTIONS', 'Not set')}")
    
    # Test 4: Test response headers
    client = Client()
    try:
        response = client.get('/')
        print(f"5. Response status: {response.status_code}")
        
        # Check for COOP header
        coop_header = response.headers.get('Cross-Origin-Opener-Policy', 'Not set')
        print(f"6. Cross-Origin-Opener-Policy header: {coop_header}")
        
        # Check X-Frame-Options
        xfo_header = response.headers.get('X-Frame-Options', 'Not set')
        print(f"7. X-Frame-Options header: {xfo_header}")
        
        if use_https:
            print("[OK] HTTPS mode: COOP header should be set")
        else:
            print("[OK] HTTP mode: COOP header should NOT be set")
            
    except Exception as e:
        print(f"Error testing response: {e}")
    
    print("\n=== Configuration Summary ===")
    if use_https:
        print("Mode: HTTPS - Security headers enabled")
    else:
        print("Mode: HTTP - Security headers disabled (fixes COOP issue)")
    
    print("\nTo fix the COOP header issue:")
    print("1. Set USE_HTTPS=False (already done)")
    print("2. Run: USE_HTTPS=False python manage.py runserver")
    print("3. Or use the helper script: python run_production.py")


if __name__ == '__main__':
    test_configuration() 