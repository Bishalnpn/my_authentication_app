
# Create your views here.
from django.shortcuts import render, redirect
from .models import MyUser
from django.contrib.auth.hashers import make_password, check_password
from functools import wraps

# Helper decorator to protect views
def login_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get('user_id'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def register_view(request):
    """Simple registration: saves username + hashed password."""
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            error = "Username and password required."
        elif MyUser.objects.filter(username=username).exists():
            error = "Username already taken."
        else:
            # Use Django's make_password for safe hashing (includes salt + iterations)
            password_hash = make_password(password)
            MyUser.objects.create(username=username, password_hash=password_hash)
            return redirect('login')

    return render(request, 'accounts/register.html', {'error': error})


def login_view(request):
    """Authenticate user and set session if credentials match."""
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        try:
            user = MyUser.objects.get(username=username)
            # check_password compares plain password + stored hash safely
            if check_password(password, user.password_hash):
                # login success: set session
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                return redirect('dashboard')
            else:
                error = "Invalid username or password."
        except MyUser.DoesNotExist:
            error = "Invalid username or password."

    return render(request, 'accounts/login.html', {'error': error})


@login_required
def dashboard(request):
    """Protected page — only for logged-in users."""
    user_id = request.session.get('user_id')
    user = MyUser.objects.get(id=user_id)
    return render(request, 'accounts/dashboard.html', {'user': user})


def logout_view(request):
    """Log the user out by clearing the session."""
    request.session.flush()
    return redirect('login')