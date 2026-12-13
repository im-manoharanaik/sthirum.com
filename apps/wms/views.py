
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from apps.customers.models import Customer

from .models import (
    Warehouse,
    WarehouseLocation,
    WarehouseContract,
    WarehouseProduct,
    MaterialInward,
    Pallet,
    InventoryBalance,
    StockMovement,
    DispatchOrder,
    DispatchOrderLine,
)


# =========================================================
# COMMON HELPERS
# =========================================================

def _warehouse_context():
    return {
        "warehouses": Warehouse.objects.filter(is_active=True),
        "customers": Customer.objects.filter(is_active=True),
    }


def _decimal_value(value, default="0"):
    try:
        return Decimal(value or default)
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(default)


# =========================================================
# 1. WMS DASHBOARD
# =========================================================

@login_required
def dashboard(request):

    context = {
        "total_warehouses": Warehouse.objects.filter(
            is_active=True
        ).count(),

        "total_locations": WarehouseLocation.objects.filter(
            is_active=True
        ).count(),

        "total_customers": WarehouseContract.objects.filter(
            status="ACTIVE"
        ).values("customer_id").distinct().count(),

        "total_contracts": WarehouseContract.objects.filter(
            status="ACTIVE"
        ).count(),

        "total_products": WarehouseProduct.objects.filter(
            is_active=True
        ).count(),

        "total_pallets": Pallet.objects.count(),

        "occupied_pallets": Pallet.objects.filter(
            status__in=["OCCUPIED", "PARTIAL"]
        ).count(),

        "available_pallets": Pallet.objects.filter(
            status="AVAILABLE"
        ).count(),

        "total_stock": InventoryBalance.objects.aggregate(
            total=Sum("quantity")
        )["total"] or Decimal("0"),

        "pending_inwards": MaterialInward.objects.filter(
            status__in=["DRAFT", "RECEIVED", "INSPECTION"]
        ).count(),

        "completed_inwards": MaterialInward.objects.filter(
            status="COMPLETED"
        ).count(),

        "pending_dispatches": DispatchOrder.objects.filter(
            status__in=["DRAFT", "PENDING", "PICKING", "PACKING", "READY"]
        ).count(),

        "completed_dispatches": DispatchOrder.objects.filter(
            status="DISPATCHED"
        ).count(),

        "recent_inwards": MaterialInward.objects.select_related(
            "customer", "warehouse"
        ).order_by("-created_at")[:5],

        "recent_dispatches": DispatchOrder.objects.select_related(
            "customer", "warehouse"
        ).order_by("-created_at")[:5],
    }

    return render(request, "warehouse/dashboard.html", context)


# =========================================================
# 2. CUSTOMER MANAGEMENT
# =========================================================

@login_required
def customer_list(request):

    customers = Customer.objects.all().order_by("-created_at")

    search = request.GET.get("search", "").strip()

    if search:
        customers = customers.filter(
            company_name__icontains=search
        ) | customers.filter(
            customer_code__icontains=search
        ) | customers.filter(
            phone__icontains=search
        )

    context = {
        "customers": customers,
        "search": search,
        "total_customers": Customer.objects.count(),
    }

    return render(
        request,
        "warehouse/customer_onboarding.html",
        context
    )


@login_required
def customer_create(request):

    if request.method == "POST":

        customer_code = request.POST.get("customer_code", "").strip()
        company_name = request.POST.get("company_name", "").strip()
        customer_type = request.POST.get("customer_type", "BUSINESS")
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        alternate_phone = request.POST.get("alternate_phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()
        pincode = request.POST.get("pincode", "").strip()
        country = request.POST.get("country", "India").strip()

        if not customer_code:
            messages.error(request, "Customer code is required.")

        elif Customer.objects.filter(
            customer_code__iexact=customer_code
        ).exists():
            messages.error(request, "Customer code already exists.")

        elif customer_type not in ["BUSINESS", "INDIVIDUAL"]:
            messages.error(request, "Invalid customer type.")

        else:
            Customer.objects.create(
                customer_code=customer_code,
                company_name=company_name,
                customer_type=customer_type,
                email=email,
                phone=phone,
                alternate_phone=alternate_phone,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
                country=country,
            )

            messages.success(
                request,
                "Customer registered successfully."
            )

            return redirect("wms:customer_list")

    return render(
        request,
        "warehouse/customer_onboarding.html",
        {"form_mode": "create"}
    )


# =========================================================
# 3. WAREHOUSE LOCATION MANAGEMENT
# =========================================================

@login_required
def location_list(request):

    locations = WarehouseLocation.objects.select_related(
        "warehouse", "parent"
    ).all()

    warehouse_id = request.GET.get("warehouse")

    if warehouse_id:
        locations = locations.filter(warehouse_id=warehouse_id)

    context = {
        "locations": locations,
        **_warehouse_context(),
    }

    return render(
        request,
        "warehouse/warehouse_locations.html",
        context
    )


# =========================================================
# 4. STORAGE MANAGEMENT
# =========================================================

@login_required
def storage_list(request):

    inventory = InventoryBalance.objects.select_related(
        "customer",
        "warehouse",
        "product",
        "pallet",
        "location",
    ).filter(quantity__gt=0)

    customer_id = request.GET.get("customer")
    warehouse_id = request.GET.get("warehouse")

    if customer_id:
        inventory = inventory.filter(customer_id=customer_id)

    if warehouse_id:
        inventory = inventory.filter(warehouse_id=warehouse_id)

    context = {
        "inventory": inventory,
        "total_storage_records": inventory.count(),
        "total_quantity": inventory.aggregate(
            total=Sum("quantity")
        )["total"] or Decimal("0"),
        **_warehouse_context(),
    }

    return render(
        request,
        "warehouse/storage.html",
        context
    )


# =========================================================
# 5. MATERIAL INWARD
# =========================================================

@login_required
def inward_list(request):

    inwards = MaterialInward.objects.select_related(
        "customer", "warehouse", "contract"
    ).prefetch_related("items").all()

    customer_id = request.GET.get("customer")
    warehouse_id = request.GET.get("warehouse")
    status = request.GET.get("status")

    if customer_id:
        inwards = inwards.filter(customer_id=customer_id)

    if warehouse_id:
        inwards = inwards.filter(warehouse_id=warehouse_id)

    if status:
        inwards = inwards.filter(status=status)

    context = {
        "inwards": inwards,
        "total_inwards": inwards.count(),
        **_warehouse_context(),
    }

    return render(
        request,
        "warehouse/material_inward.html",
        context
    )


@login_required
def inward_detail(request, pk):

    inward = get_object_or_404(
        MaterialInward.objects.select_related(
            "customer", "warehouse", "contract"
        ).prefetch_related("items__product"),
        pk=pk
    )

    return render(
        request,
        "warehouse/inward_detail.html",
        {"inward": inward}
    )


# =========================================================
# 6. PALLET MANAGEMENT
# =========================================================

@login_required
def pallet_list(request):

    pallets = Pallet.objects.select_related(
        "customer", "warehouse", "location"
    ).all()

    customer_id = request.GET.get("customer")
    warehouse_id = request.GET.get("warehouse")
    status = request.GET.get("status")

    if customer_id:
        pallets = pallets.filter(customer_id=customer_id)

    if warehouse_id:
        pallets = pallets.filter(warehouse_id=warehouse_id)

    if status:
        pallets = pallets.filter(status=status)

    context = {
        "pallets": pallets,
        "total_pallets": pallets.count(),
        **_warehouse_context(),
    }

    return render(
        request,
        "warehouse/pallet_management.html",
        context
    )


# =========================================================
# 7. INVENTORY MANAGEMENT
# =========================================================

@login_required
def inventory_list(request):

    inventory = InventoryBalance.objects.select_related(
        "customer",
        "warehouse",
        "product",
        "pallet",
        "location",
    ).all()

    customer_id = request.GET.get("customer")
    warehouse_id = request.GET.get("warehouse")
    product_id = request.GET.get("product")

    if customer_id:
        inventory = inventory.filter(customer_id=customer_id)

    if warehouse_id:
        inventory = inventory.filter(warehouse_id=warehouse_id)

    if product_id:
        inventory = inventory.filter(product_id=product_id)

    context = {
        "inventory": inventory,
        "total_records": inventory.count(),
        "total_quantity": inventory.aggregate(
            total=Sum("quantity")
        )["total"] or Decimal("0"),
        **_warehouse_context(),
        "products": WarehouseProduct.objects.filter(is_active=True),
    }

    return render(
        request,
        "warehouse/inventory.html",
        context
    )


# =========================================================
# 8. PICKING
# =========================================================

@login_required
def picking_list(request):

    dispatches = DispatchOrder.objects.select_related(
        "customer", "warehouse"
    ).prefetch_related("items__product").filter(
        status__in=["PENDING", "PICKING"]
    )

    context = {
        "dispatches": dispatches,
        "orders": dispatches,
    }

    return render(
        request,
        "warehouse/picking.html",
        context
    )


# =========================================================
# 9. PACKING
# =========================================================

@login_required
def packing_list(request):

    dispatches = DispatchOrder.objects.select_related(
        "customer", "warehouse"
    ).prefetch_related("items__product").filter(
        status__in=["PICKING", "PACKING"]
    )

    context = {
        "dispatches": dispatches,
        "orders": dispatches,
    }

    return render(
        request,
        "warehouse/packing.html",
        context
    )


# =========================================================
# 10. DISPATCH ORDERS
# =========================================================

@login_required
def dispatch_list(request):

    dispatches = DispatchOrder.objects.select_related(
        "customer", "warehouse", "contract"
    ).prefetch_related("items__product").all()

    customer_id = request.GET.get("customer")
    warehouse_id = request.GET.get("warehouse")
    status = request.GET.get("status")

    if customer_id:
        dispatches = dispatches.filter(customer_id=customer_id)

    if warehouse_id:
        dispatches = dispatches.filter(warehouse_id=warehouse_id)

    if status:
        dispatches = dispatches.filter(status=status)

    context = {
        "dispatches": dispatches,
        "total_dispatches": dispatches.count(),
        **_warehouse_context(),
    }

    return render(
        request,
        "warehouse/dispatch_orders.html",
        context
    )


# =========================================================
# 11. CREATE DISPATCH ORDER
# =========================================================

@login_required
def dispatch_create(request):

    if request.method == "POST":

        customer_id = request.POST.get("customer")
        warehouse_id = request.POST.get("warehouse")
        contract_id = request.POST.get("contract")

        try:
            customer = Customer.objects.get(
                pk=customer_id,
                is_active=True
            )

            warehouse = Warehouse.objects.get(
                pk=warehouse_id,
                is_active=True
            )

            contract = None

            if contract_id:
                contract = WarehouseContract.objects.get(
                    pk=contract_id,
                    customer=customer,
                    warehouse=warehouse,
                    status="ACTIVE"
                )

            order_date = timezone.now()

            dispatch_number = request.POST.get(
                "dispatch_number", ""
            ).strip()

            if not dispatch_number:
                messages.error(
                    request,
                    "Dispatch number is required."
                )
                return redirect("wms:dispatch_create")

            with transaction.atomic():

                dispatch = DispatchOrder.objects.create(
                    dispatch_number=dispatch_number,
                    customer=customer,
                    warehouse=warehouse,
                    contract=contract,
                    order_date=order_date,
                    requested_dispatch_date=request.POST.get(
                        "requested_dispatch_date"
                    ) or None,
                    delivery_address=request.POST.get(
                        "delivery_address", ""
                    ),
                    contact_person=request.POST.get(
                        "contact_person", ""
                    ),
                    contact_phone=request.POST.get(
                        "contact_phone", ""
                    ),
                    vehicle_number=request.POST.get(
                        "vehicle_number", ""
                    ),
                    transporter_name=request.POST.get(
                        "transporter_name", ""
                    ),
                    reference_number=request.POST.get(
                        "reference_number", ""
                    ),
                    remarks=request.POST.get("remarks", ""),
                    status="PENDING",
                )

                product_ids = request.POST.getlist("product[]")
                quantities = request.POST.getlist("quantity[]")

                for product_id, quantity in zip(
                    product_ids, quantities
                ):

                    product = WarehouseProduct.objects.get(
                        pk=product_id,
                        customer=customer,
                        is_active=True
                    )

                    requested_quantity = _decimal_value(quantity)

                    if requested_quantity <= 0:
                        raise ValueError(
                            "Dispatch quantity must be greater than zero."
                        )

                    DispatchOrderLine.objects.create(
                        dispatch=dispatch,
                        product=product,
                        requested_quantity=requested_quantity,
                    )

            messages.success(
                request,
                "Dispatch order created successfully."
            )

            return redirect("wms:dispatch_list")

        except (
            Customer.DoesNotExist,
            Warehouse.DoesNotExist,
            WarehouseContract.DoesNotExist,
            WarehouseProduct.DoesNotExist,
        ):
            messages.error(
                request,
                "Invalid customer, warehouse, contract or product selection."
            )

        except (ValueError, InvalidOperation) as error:
            messages.error(request, str(error))

    context = {
        **_warehouse_context(),
        "products": WarehouseProduct.objects.filter(is_active=True),
        "contracts": WarehouseContract.objects.filter(status="ACTIVE"),
    }

    return render(
        request,
        "warehouse/dispatch_create.html",
        context
    )


# =========================================================
# 12. MATERIAL OUTWARD
# =========================================================

@login_required
def outward_list(request):

    dispatches = DispatchOrder.objects.select_related(
        "customer", "warehouse"
    ).prefetch_related("items__product").filter(
        status__in=["READY", "DISPATCHED", "DELIVERED"]
    )

    context = {
        "dispatches": dispatches,
        "outward_orders": dispatches,
    }

    return render(
        request,
        "warehouse/material_outward.html",
        context
    )
