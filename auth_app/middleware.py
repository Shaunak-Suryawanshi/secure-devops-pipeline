from django.http import JsonResponse
from django.conf import settings
from .redis_utils import check_rate_limit, is_blocked


def get_client_ip(request):
    """
    Extract client IP address from request.
    Handles proxy headers for real-world deployments.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class RateLimitMiddleware:
    """
    Middleware to apply rate limiting to specific endpoints.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Skip rate limiting for static files and admin
        if request.path.startswith('/static/') or request.path.startswith('/admin/'):
            return self.get_response(request)
        
        # Get client IP
        ip_address = get_client_ip(request)
        
        # Apply rate limiting based on endpoint
        if request.path == '/login/':
            # Check if IP is blocked due to brute-force
            is_ip_blocked, block_ttl = is_blocked(ip_address, prefix='block')
            if is_ip_blocked:
                return JsonResponse({
                    'error': 'Too many failed login attempts. Please try again later.',
                    'retry_after': block_ttl
                }, status=429)
            
            # Rate limit login attempts
            is_allowed, remaining, retry_after = check_rate_limit(
                identifier=ip_address,
                max_attempts=settings.RATE_LIMIT_LOGIN_ATTEMPTS,
                period=settings.RATE_LIMIT_LOGIN_PERIOD,
                prefix='rate_limit:login'
            )
            
            if not is_allowed:
                return JsonResponse({
                    'error': 'Too many login attempts. Please slow down.',
                    'retry_after': retry_after,
                    'remaining': remaining
                }, status=429)
        
        elif request.path == '/register/':
            # Rate limit registration attempts
            is_allowed, remaining, retry_after = check_rate_limit(
                identifier=ip_address,
                max_attempts=settings.RATE_LIMIT_REGISTRATION_ATTEMPTS,
                period=settings.RATE_LIMIT_REGISTRATION_PERIOD,
                prefix='rate_limit:register'
            )
            
            if not is_allowed:
                return JsonResponse({
                    'error': 'Too many registration attempts. Please try again later.',
                    'retry_after': retry_after,
                    'remaining': remaining
                }, status=429)
        
        response = self.get_response(request)
        
        # Add rate limit headers to response
        if request.path == '/login/':
            response['X-RateLimit-Limit'] = str(settings.RATE_LIMIT_LOGIN_ATTEMPTS)
            response['X-RateLimit-Remaining'] = str(remaining)
            response['X-RateLimit-Reset'] = str(retry_after)
        
        return response
