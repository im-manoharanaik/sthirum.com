
from django.urls import path
from . import views

app_name = "wms"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("customers/", views.customer_list, name="customer_list"),
    path("customers/create/", views.customer_create, name="customer_create"),

    path("locations/", views.location_list, name="location_list"),

    path("storage/", views.storage_list, name="storage_list"),

    path("inward/", views.inward_list, name="inward_list"),
    path("inward/<int:pk>/", views.inward_detail, name="inward_detail"),

    path("pallets/", views.pallet_list, name="pallet_list"),

    path("inventory/", views.inventory_list, name="inventory_list"),

    path("picking/", views.picking_list, name="picking_list"),

    path("packing/", views.packing_list, name="packing_list"),

    path("dispatch/", views.dispatch_list, name="dispatch_list"),
    path("dispatch/create/", views.dispatch_create, name="dispatch_create"),

    path("outward/", views.outward_list, name="outward_list"),
]
