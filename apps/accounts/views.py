from django.contrib.auth.views import LoginView, LogoutView
from .forms import BrandedAuthenticationForm

class PortalLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = BrandedAuthenticationForm
    redirect_authenticated_user = True

class PortalLogoutView(LogoutView):
    pass
