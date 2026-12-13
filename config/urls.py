from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # Public Website
    path("", include("apps.website.urls")),

    # Customer and Staff Login
    path("portal/", include("apps.accounts.urls")),

    # CRM
    path("portal/", include("apps.crm.urls")),

    # Enquiries
    path("portal/enquiries/", include("apps.enquiries.urls")),

    # WMS
    path("portal/wms/", include("apps.wms.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )