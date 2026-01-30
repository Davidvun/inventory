"""
Accounts Views - Authentication and User Management
"""
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator
from .models import User, Role, UserRole
from businesses.models import Business


def landing_page(request):
    """Landing page for the platform"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/landing.html')


def login_view(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name()}!')
                
                # Redirect based on user type
                if user.is_super_admin():
                    return redirect('admin_dashboard')
                else:
                    return redirect('dashboard')
            else:
                messages.error(request, 'Your account has been deactivated.')
        else:
            messages.error(request, 'Invalid email or password.')
    
    return render(request, 'accounts/login.html')


def register_view(request):
    """User registration - Creates new business with owner"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        # Get form data
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        business_name = request.POST.get('business_name')
        industry = request.POST.get('industry')
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register.html')
        
        try:
            with transaction.atomic():
                # Create business first
                business = Business.objects.create(
                    name=business_name,
                    industry=industry,
                    is_active=True
                )
                
                # Create user as business owner
                user = User.objects.create_user(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone,
                    user_type='BUSINESS_OWNER',
                    business=business
                )
                
                # Assign owner to business
                business.owner = user
                business.save()
                
                # Assign OWNER role
                owner_role, _ = Role.objects.get_or_create(
                    name='OWNER',
                    defaults=Role.get_default_permissions('OWNER')
                )
                UserRole.objects.create(user=user, role=owner_role, assigned_by=user)
                
                messages.success(request, 'Account created successfully! Please login.')
                return redirect('login')
                
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
    
    return render(request, 'accounts/register.html')


@login_required
def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard(request):
    """Main dashboard - redirects based on user type"""
    if request.user.is_super_admin():
        return redirect('admin_dashboard')
    
    # Business dashboard
    context = {
        'user': request.user,
        'business': request.user.business,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def admin_dashboard(request):
    """Super Admin Dashboard"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    businesses = Business.objects.all().order_by('-created_at')
    
    # Statistics
    stats = {
        'total_businesses': businesses.count(),
        'active_businesses': businesses.filter(is_active=True).count(),
        'suspended_businesses': businesses.filter(is_active=False).count(),
        'total_users': User.objects.filter(user_type__in=['BUSINESS_OWNER', 'BUSINESS_STAFF']).count(),
    }
    
    context = {
        'businesses': businesses[:10],  # Latest 10
        'stats': stats,
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
def profile_view(request):
    """User profile view and edit"""
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'accounts/profile.html')


@login_required
def users_list(request):
    """List all users in the business (for owners and managers)"""
    # Check permissions
    if not request.user.is_business_owner():
        user_roles = request.user.user_roles.filter(is_active=True)
        has_permission = any(ur.role.can_manage_users for ur in user_roles)
        if not has_permission:
            messages.error(request, 'You do not have permission to manage users.')
            return redirect('dashboard')
    
    users = User.objects.filter(business=request.user.business).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    users_page = paginator.get_page(page_number)
    
    context = {
        'users': users_page,
    }
    return render(request, 'accounts/users_list.html', context)


@login_required
def add_user(request):
    """Add new user to business"""
    # Check permissions
    if not request.user.is_business_owner():
        user_roles = request.user.user_roles.filter(is_active=True)
        has_permission = any(ur.role.can_manage_users for ur in user_roles)
        if not has_permission:
            messages.error(request, 'You do not have permission to add users.')
            return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role_id = request.POST.get('role')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('add_user')
        
        try:
            with transaction.atomic():
                # Create user
                user = User.objects.create_user(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    user_type='BUSINESS_STAFF',
                    business=request.user.business
                )
                
                # Assign role
                role = Role.objects.get(id=role_id)
                UserRole.objects.create(
                    user=user,
                    role=role,
                    assigned_by=request.user
                )
                
                messages.success(request, f'User {email} added successfully!')
                return redirect('users_list')
        except Exception as e:
            messages.error(request, f'Failed to add user: {str(e)}')
    
    roles = Role.objects.all()
    context = {'roles': roles}
    return render(request, 'accounts/add_user.html', context)
