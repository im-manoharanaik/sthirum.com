
from django.contrib import admin

from .models import (
    Warehouse,
    WarehouseLocation,
    WarehouseContract,
    ContractRate,
    WarehouseProduct,
    MaterialInward,
    MaterialInwardLine,
    Pallet,
    InventoryBalance,
    StockMovement,
    DispatchOrder,
    DispatchOrderLine,
)


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("warehouse_code", "name", "city", "state", "is_active")
    search_fields = ("warehouse_code", "name", "city")
    list_filter = ("is_active", "state")


@admin.register(WarehouseLocation)
class WarehouseLocationAdmin(admin.ModelAdmin):
    list_display = (
        "warehouse", "location_code", "location_name",
        "location_type", "parent", "is_active"
    )
    list_filter = ("warehouse", "location_type", "is_active")
    search_fields = ("location_code", "location_name")


class ContractRateInline(admin.TabularInline):
    model = ContractRate
    extra = 1


@admin.register(WarehouseContract)
class WarehouseContractAdmin(admin.ModelAdmin):
    list_display = (
        "contract_number", "customer", "warehouse",
        "start_date", "end_date", "billing_cycle", "status"
    )
    list_filter = ("status", "billing_cycle", "warehouse")
    search_fields = ("contract_number", "customer__company_name")
    inlines = [ContractRateInline]


@admin.register(ContractRate)
class ContractRateAdmin(admin.ModelAdmin):
    list_display = (
        "contract", "rate_type", "rate",
        "effective_from", "effective_to", "is_active"
    )
    list_filter = ("rate_type", "is_active")
    search_fields = ("contract__contract_number", "description")


@admin.register(WarehouseProduct)
class WarehouseProductAdmin(admin.ModelAdmin):
    list_display = ("sku_code", "product_name", "customer", "uom", "is_active")
    list_filter = ("customer", "uom", "is_active")
    search_fields = ("sku_code", "product_name", "customer__company_name")


class MaterialInwardLineInline(admin.TabularInline):
    model = MaterialInwardLine
    extra = 1


@admin.register(MaterialInward)
class MaterialInwardAdmin(admin.ModelAdmin):
    list_display = (
        "inward_number", "customer", "warehouse",
        "inward_date", "vehicle_number", "status"
    )
    list_filter = ("status", "warehouse")
    search_fields = ("inward_number", "customer__company_name")
    inlines = [MaterialInwardLineInline]


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = (
        "pallet_code", "customer", "warehouse",
        "location", "status", "capacity_kg"
    )
    list_filter = ("warehouse", "status")
    search_fields = ("pallet_code", "barcode")


@admin.register(InventoryBalance)
class InventoryBalanceAdmin(admin.ModelAdmin):
    list_display = (
        "customer", "warehouse", "product",
        "pallet", "location", "quantity", "reserved_quantity"
    )
    list_filter = ("warehouse", "customer")
    search_fields = ("product__sku_code", "product__product_name")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "created_at", "customer", "warehouse",
        "product", "movement_type", "quantity", "reference_number"
    )
    list_filter = ("movement_type", "warehouse", "created_at")
    search_fields = ("reference_number", "product__sku_code")


class DispatchOrderLineInline(admin.TabularInline):
    model = DispatchOrderLine
    extra = 1


@admin.register(DispatchOrder)
class DispatchOrderAdmin(admin.ModelAdmin):
    list_display = (
        "dispatch_number", "customer", "warehouse",
        "order_date", "status", "vehicle_number"
    )
    list_filter = ("status", "warehouse")
    search_fields = ("dispatch_number", "customer__company_name")
    inlines = [DispatchOrderLineInline]


@admin.register(DispatchOrderLine)
class DispatchOrderLineAdmin(admin.ModelAdmin):
    list_display = (
        "dispatch", "product", "requested_quantity",
        "picked_quantity", "dispatched_quantity"
    )
    search_fields = ("dispatch__dispatch_number", "product__sku_code")
