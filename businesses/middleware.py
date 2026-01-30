"""
Tenant Middleware - Ensures data isolation between businesses
Automatically filters queries based on the current user's business
"""
from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect
from django.contrib import messages


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to handle multi-tenant data isolation
    Sets the current tenant (business) in the request for easy access
    """
    
    def process_request(self, request):
        """Set current business in request"""
        if request.user.is_authenticated:
            # Super admin has no business
            if request.user.is_super_admin():
                request.tenant = None
                request.is_super_admin = True
            else:
                # Regular users must have a business
                if not request.user.business:
                    messages.error(request, 'Your account is not associated with any business.')
                    return redirect('login')
                
                # Check if business is active
                if request.user.business.is_suspended or not request.user.business.is_active:
                    messages.error(request, 'Your business account has been suspended. Please contact support.')
                    return redirect('login')
                
                request.tenant = request.user.business
                request.is_super_admin = False
        else:
            request.tenant = None
            request.is_super_admin = False
        
        return None
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """Additional processing for views if needed"""
        return None


class TenantQuerySetMixin:
    """
    Mixin to automatically filter querysets by tenant
    Add this to models that should be tenant-specific
    """
    
    def get_queryset(self):
        """Override to filter by tenant"""
        queryset = super().get_queryset()
        request = getattr(self, 'request', None)
        
        if request and hasattr(request, 'tenant') and request.tenant:
            # Filter by business if the model has a business field
            if hasattr(self.model, 'business'):
                queryset = queryset.filter(business=request.tenant)
        
        return queryset
