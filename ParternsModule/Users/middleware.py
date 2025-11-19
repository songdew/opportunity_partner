# middleware.py

from django.shortcuts import redirect
from django.urls import reverse

class RoleBasedAdminRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if the request is for the admin site
        # if request.path.startswith('/admin/'):
        #     if request.user.is_authenticated:
        #         if request.user.is_partner:
        #             return redirect(reverse('partner_admin:index'))
        #         elif request.user.is_superuser:
        #             return self.get_response(request)

        return self.get_response(request)
