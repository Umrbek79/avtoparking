#!/usr/bin/env python
"""
Test script to verify logout API endpoint.
"""
import os
import sys
import django
import requests
from django.test import Client
from django.conf import settings


def test_logout_endpoint():
    """Test the logout API endpoint."""
    
    # Set up Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
    django.setup()
    
    print("=== Testing Logout API Endpoint ===")
    
    # Test 1: Check if endpoint exists
    client = Client()
    
    # First, let's try to login to get a session
    print("1. Testing login first...")
    login_response = client.post('/api/auth/login/', {
        'username': 'admin',  # Replace with actual test user
        'password': 'admin'   # Replace with actual test password
    })
    
    print(f"   Login response status: {login_response.status_code}")
    
    # Test 2: Test logout endpoint
    print("\n2. Testing logout endpoint...")
    logout_response = client.post('/api/auth/logout/')
    
    print(f"   Logout response status: {logout_response.status_code}")
    print(f"   Logout response content: {logout_response.content.decode()}")
    
    # Test 3: Check if user is actually logged out
    print("\n3. Verifying logout...")
    user_response = client.get('/api/auth/user/')
    print(f"   User check response status: {user_response.status_code}")
    
    if logout_response.status_code == 200:
        print("[OK] Logout endpoint is working correctly!")
    else:
        print("[FAIL] Logout endpoint has issues!")
        print(f"   Status code: {logout_response.status_code}")
        print(f"   Response: {logout_response.content.decode()}")


def test_cors_headers():
    """Test CORS headers."""
    print("\n=== Testing CORS Configuration ===")
    
    # Check if corsheaders is installed
    try:
        import corsheaders
        print("[OK] django-cors-headers is installed")
    except ImportError:
        print("[FAIL] django-cors-headers is NOT installed")
        return
    
    # Check if middleware is loaded
    if 'corsheaders.middleware.CorsMiddleware' in settings.MIDDLEWARE:
        print("[OK] CORS middleware is loaded")
    else:
        print("[FAIL] CORS middleware is NOT loaded")
    
    # Check CORS settings
    print(f"CORS_ALLOW_ALL_ORIGINS: {getattr(settings, 'CORS_ALLOW_ALL_ORIGINS', 'Not set')}")
    print(f"CORS_ALLOW_CREDENTIALS: {getattr(settings, 'CORS_ALLOW_CREDENTIALS', 'Not set')}")


if __name__ == '__main__':
    test_logout_endpoint()
    test_cors_headers() 