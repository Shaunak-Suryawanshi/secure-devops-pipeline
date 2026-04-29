from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpRequest
from django.conf import settings
from .forms import RegistrationForm
from .models import FailedLoginAttempt
from .redis_utils import (
    increment_failed_attempts,
    get_failed_attempts,
    set_block,
    reset_failed_attempts,
    is_blocked
)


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


def register_view(request):
    """
    User registration view.
    Creates a new user account with Django's built-in User model.
    Password is automatically hashed by Django.
    """
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    
    return render(request, 'auth_app/register.html', {'form': form})


def login_view(request):
    """
    User login view with failed login tracking and brute-force protection.
    - Authenticates user credentials
    - Creates session on success
    - Records failed attempts for security monitoring
    - Implements brute-force protection using Redis
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        ip_address = get_client_ip(request)
        
        # Check if IP is blocked due to brute-force
        is_ip_blocked, block_ttl = is_blocked(ip_address, prefix='block')
        if is_ip_blocked:
            minutes = block_ttl // 60
            messages.error(
                request,
                f'Too many failed login attempts. Your IP has been blocked for {minutes} minutes.'
            )
            return render(request, 'auth_app/login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Successful login - reset failed attempts
            reset_failed_attempts(ip_address, prefix='failed_attempts')
            reset_failed_attempts(username, prefix='failed_attempts:user')
            
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            # Record failed login attempt in database
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            FailedLoginAttempt.objects.create(
                username=username,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            # Increment failed attempts in Redis
            ip_failed_count = increment_failed_attempts(ip_address, prefix='failed_attempts')
            user_failed_count = increment_failed_attempts(username, prefix='failed_attempts:user')
            
            # Check if we should block the IP
            if ip_failed_count >= settings.BRUTE_FORCE_MAX_ATTEMPTS:
                set_block(ip_address, settings.BRUTE_FORCE_BLOCK_DURATION, prefix='block')
                messages.error(
                    request,
                    f'Too many failed login attempts. Your IP has been blocked for 15 minutes.'
                )
            else:
                remaining = settings.BRUTE_FORCE_MAX_ATTEMPTS - ip_failed_count
                messages.error(
                    request,
                    f'Invalid username or password. {remaining} attempts remaining before block.'
                )
    
    return render(request, 'auth_app/login.html')


@login_required
def dashboard_view(request):
    """
    Protected dashboard view.
    Only accessible to authenticated users.
    """
    # Get failed login attempts for this user's username
    failed_attempts = FailedLoginAttempt.objects.filter(
        username=request.user.username
    ).count()
    
    context = {
        'user': request.user,
        'failed_attempts': failed_attempts,
    }
    return render(request, 'auth_app/dashboard.html', context)


@login_required
def logout_view(request):
    """
    User logout view.
    Destroys session and redirects to login.
    """
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')
