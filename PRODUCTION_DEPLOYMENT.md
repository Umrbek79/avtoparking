# Production Deployment Guide

## Cross-Origin-Opener-Policy Header Issue Fix

The error you're seeing occurs because Django's SecurityMiddleware is setting the `Cross-Origin-Opener-Policy` header, but your site is not served over HTTPS. This header is only effective and allowed when the site is served over HTTPS or localhost.

## Solutions

### Option 1: Use HTTP with Disabled Security Headers (Recommended for Development)

1. **Set the environment variable:**
   ```bash
   export USE_HTTPS=False
   ```

2. **Run the server:**
   ```bash
   python run_production.py
   ```

   Or manually:
   ```bash
   USE_HTTPS=False python manage.py runserver 0.0.0.0:8000
   ```

### Option 2: Use HTTPS (Recommended for Production)

1. **Set up SSL/TLS certificates** (using Let's Encrypt or your hosting provider)

2. **Set the environment variable:**
   ```bash
   export USE_HTTPS=True
   ```

3. **Run with HTTPS:**
   ```bash
   USE_HTTPS=True python manage.py runserver 0.0.0.0:8000 --insecure
   ```

   Note: For production, use a proper WSGI server like Gunicorn with HTTPS.

### Option 3: Use localhost (Development Only)

If you're running locally, use `localhost` instead of an IP address:
```bash
python manage.py runserver localhost:8000
```

## Configuration Details

### What Changed

1. **Added conditional security headers** in `settings.py`
2. **Created custom middleware** (`jarima/middleware.py`) to handle headers conditionally
3. **Created production settings** (`jarima_maydon/settings_production.py`)
4. **Added helper script** (`run_production.py`)

### Security Headers Controlled

- `Cross-Origin-Opener-Policy` - Only set when using HTTPS
- `X-Frame-Options` - Set to `SAMEORIGIN` for HTTP, `DENY` for HTTPS
- `SECURE_REFERRER_POLICY` - Only set when using HTTPS
- `SECURE_CONTENT_TYPE_NOSNIFF` - Only set when using HTTPS
- `SECURE_BROWSER_XSS_FILTER` - Only set when using HTTPS

## Production Deployment Steps

### 1. Environment Setup

```bash
# Set production environment variables
export DJANGO_SETTINGS_MODULE=jarima_maydon.settings
export USE_HTTPS=False  # or True if using HTTPS
export DJANGO_SECRET_KEY="your-secure-secret-key-here"
```

### 2. Database Migration

```bash
python manage.py migrate
python manage.py collectstatic
```

### 3. Run with Gunicorn (Production)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn jarima_maydon.wsgi:application --bind 0.0.0.0:8000
```

### 4. With Nginx (Recommended)

Create an Nginx configuration:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /static/ {
        alias /path/to/your/project/staticfiles/;
    }

    location /media/ {
        alias /path/to/your/project/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Troubleshooting

### Still seeing the COOP header error?

1. **Check if the middleware is loaded:**
   ```python
   # In Django shell
   from django.conf import settings
   print('jarima.middleware.ConditionalSecurityHeadersMiddleware' in settings.MIDDLEWARE)
   ```

2. **Verify environment variable:**
   ```python
   import os
   print(os.environ.get('USE_HTTPS', 'False'))
   ```

3. **Check response headers:**
   ```python
   # In Django shell
   from django.test import Client
   client = Client()
   response = client.get('/')
   print(response.headers)
   ```

### For HTTPS deployment

1. **Get SSL certificate** (Let's Encrypt):
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

2. **Update Nginx configuration** to redirect HTTP to HTTPS

3. **Set environment variable:**
   ```bash
   export USE_HTTPS=True
   ```

## Security Notes

- The `Cross-Origin-Opener-Policy` header is a security feature that prevents certain types of attacks
- It's only effective when served over HTTPS
- For development, it's safe to disable it
- For production, always use HTTPS and enable all security headers

## Files Modified

- `jarima_maydon/settings.py` - Added conditional security settings
- `jarima/middleware.py` - New custom middleware
- `jarima_maydon/settings_production.py` - Production settings file
- `run_production.py` - Helper script for running with correct settings
- `PRODUCTION_DEPLOYMENT.md` - This documentation 