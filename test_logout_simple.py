#!/usr/bin/env python
"""
Simple test script to verify logout API endpoint works.
"""
import os
import django
from django.test import Client
from django.conf import settings


def test_logout_endpoint():
    """Test the logout API endpoint."""
    
    # Set up Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
    django.setup()
    
    print("=== Testing Logout API Endpoint ===")
    
    client = Client()
    
    # Test 1: Test logout endpoint without authentication
    print("1. Testing logout endpoint without authentication...")
    logout_response = client.post('/api/auth/logout/')
    
    print(f"   Logout response status: {logout_response.status_code}")
    print(f"   Logout response content: {logout_response.content.decode()}")
    
    # Test 2: Test logout endpoint with GET method
    print("\n2. Testing logout endpoint with GET method...")
    logout_get_response = client.get('/api/auth/logout/')
    
    print(f"   Logout GET response status: {logout_get_response.status_code}")
    print(f"   Logout GET response content: {logout_get_response.content.decode()}")
    
    if logout_response.status_code == 200:
        print("\n[OK] Logout endpoint is working correctly!")
        return True
    else:
        print(f"\n[FAIL] Logout endpoint has issues!")
        print(f"   Status code: {logout_response.status_code}")
        print(f"   Response: {logout_response.content.decode()}")
        return False


def test_cors_configuration():
    """Test CORS configuration."""
    print("\n=== Testing CORS Configuration ===")
    
    # Check if corsheaders is installed
    try:
        import corsheaders
        print("[OK] django-cors-headers is installed")
    except ImportError:
        print("[FAIL] django-cors-headers is NOT installed")
        return False
    
    # Check if middleware is loaded
    if 'corsheaders.middleware.CorsMiddleware' in settings.MIDDLEWARE:
        print("[OK] CORS middleware is loaded")
    else:
        print("[FAIL] CORS middleware is NOT loaded")
        return False
    
    # Check CORS settings
    print(f"CORS_ALLOW_ALL_ORIGINS: {getattr(settings, 'CORS_ALLOW_ALL_ORIGINS', 'Not set')}")
    print(f"CORS_ALLOW_CREDENTIALS: {getattr(settings, 'CORS_ALLOW_CREDENTIALS', 'Not set')}")
    
    return True


if __name__ == '__main__':
    logout_works = test_logout_endpoint()
    cors_works = test_cors_configuration()
    
    print("\n=== Summary ===")
    if logout_works and cors_works:
        print("[OK] All tests passed! Logout should work.")
    else:
        print("[FAIL] Some tests failed. Check the configuration.") 