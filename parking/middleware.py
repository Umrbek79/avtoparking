"""
Custom middleware for handling security headers conditionally.
"""
import os
from django.conf import settings


class ConditionalSecurityHeadersMiddleware:
    """
    Middleware that conditionally sets security headers based on HTTPS usage.
    This prevents the Cross-Origin-Opener-Policy header from being set
    when the site is not served over HTTPS.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Check if we should set HTTPS-dependent security headers
        use_https = getattr(settings, 'USE_HTTPS', False)
        
        if not use_https:
            # Remove or don't set headers that require HTTPS
            if 'Cross-Origin-Opener-Policy' in response:
                del response['Cross-Origin-Opener-Policy']
            
            # Set less restrictive headers for HTTP
            if not response.get('X-Frame-Options'):
                response['X-Frame-Options'] = 'SAMEORIGIN'
        
        return response 