# Custom Middlewares for Job Board

from django.core.cache import cache
from django.http import JsonResponse
import time

## 1. Request Logging Middleware
# Useful for debugging API requests in development

class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Log incoming request
        print(f"📨 {request.method} {request.path} - User: {request.user}")

        response = self.get_response(request)

        # Log response
        print(f"📤 Status: {response.status_code}")
        return response

## 2. API Rate Limiting Middleware
# Prevent API abuse (useful for production)

class APIRateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only rate limit API endpoints
        if not request.path.startswith('/api/'):
            return self.get_response(request)

        # Simple rate limiting: 100 requests per minute per IP
        ip = self.get_client_ip(request)
        cache_key = f"rate_limit_{ip}"
        requests = cache.get(cache_key, [])

        # Clean old requests (older than 1 minute)
        current_time = time.time()
        requests = [req_time for req_time in requests if current_time - req_time < 60]

        if len(requests) >= 100:
            return JsonResponse({"error": "Rate limit exceeded"}, status=429)

        requests.append(current_time)
        cache.set(cache_key, requests, 60)

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

## 3. CORS Middleware (if you add frontend)
# Allows cross-origin requests from your frontend

class CORSMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Add CORS headers
        response['Access-Control-Allow-Origin'] = 'http://localhost:3000'  # Your frontend URL
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Authorization, Content-Type'

        if request.method == 'OPTIONS':
            response.status_code = 200

        return response