
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator
from decimal import Decimal

from apps.customers.models import Customer


# =========================================================
# 1. WAREHOUSE MASTER
# =========================================================

class Warehouse(models.Model):
    name = models.CharField(max_length=150)
    warehouse_code = models.CharField(max_length=30, unique=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=12, blank=True)
    total_area_sqft = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.warehouse_code} - {self.name}"


# =========================================================
# 2. WAREHOUSE LOCATIONS
# =========================================================

class WarehouseLocation(models.Model):
    LOCATION_TYPES = [
        ("ZONE", "Zone"),
        ("AISLE", "Aisle"),
        ("RACK", "Rack"),
        ("SHELF", "Shelf"),
        ("BIN", "Bin"),
        ("FLOOR", "Floor Storage"),
    ]

    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="locations"
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children"
    )
    location_code = models.CharField(max_length=50)
    location_name = models.CharField(max_length=120, blank=True)
    location_type = models.CharField(
        max_length=20, choices=LOCATION_TYPES, default="BIN"
    )
    capacity_pallets = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["warehouse", "location_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["warehouse", "location_code"],
                name="unique_warehouse_location_code"
            )
        ]

    def __str__(self):
        return f"{self.warehouse.warehouse_code} / {self.location_code}"


# =========================================================
# 3. CUSTOMER CONTRACT MANAGEMENT
# =========================================================

class WarehouseContract(models.Model):
    CONTRACT_STATUS = [
        ("DRAFT", "Draft"),
        ("ACTIVE", "Active"),
        ("EXPIRED", "Expired"),
        ("CANCELLED", "Cancelled"),
    ]

    BILLING_CYCLES = [
        ("DAILY", "Daily"),
        ("WEEKLY", "Weekly"),
        ("FORTNIGHTLY", "Fortnightly"),
        ("MONTHLY", "Monthly"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_contracts"
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="contracts"
    )
    contract_number = models.CharField(max_length=50, unique=True)
    contract_title = models.CharField(max_length=200, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    billing_cycle = models.CharField(
        max_length=20, choices=BILLING_CYCLES, default="MONTHLY"
    )
    free_storage_days = models.PositiveIntegerField(default=0)
    minimum_monthly_charge = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    payment_terms_days = models.PositiveIntegerField(default=30)
    gst_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=18
    )
    status = models.CharField(
        max_length=20, choices=CONTRACT_STATUS, default="DRAFT"
    )
    terms_and_conditions = models.TextField(blank=True)
    document = models.FileField(
        upload_to="wms/contracts/", null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.contract_number} - {self.customer}"


class ContractRate(models.Model):
    RATE_TYPES = [
        ("STORAGE_PALLET_DAY", "Storage Per Pallet Per Day"),
        ("STORAGE_PALLET_MONTH", "Storage Per Pallet Per Month"),
        ("STORAGE_SQFT_DAY", "Storage Per Sq Ft Per Day"),
        ("STORAGE_KG_DAY", "Storage Per KG Per Day"),
        ("INWARD_PALLET", "Inward Handling Per Pallet"),
        ("INWARD_KG", "Inward Handling Per KG"),
        ("OUTWARD_PALLET", "Outward Handling Per Pallet"),
        ("OUTWARD_KG", "Outward Handling Per KG"),
        ("LOADING", "Loading Charges"),
        ("UNLOADING", "Unloading Charges"),
        ("PICKING", "Picking Charges"),
        ("PACKING", "Packing Charges"),
        ("OTHER", "Other Charges"),
    ]

    contract = models.ForeignKey(
        WarehouseContract,
        on_delete=models.CASCADE,
        related_name="rates"
    )
    rate_type = models.CharField(max_length=40, choices=RATE_TYPES)
    description = models.CharField(max_length=200, blank=True)
    rate = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    minimum_quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["rate_type", "effective_from"]

    def __str__(self):
        return f"{self.contract.contract_number} - {self.get_rate_type_display()}"


# =========================================================
# 4. CUSTOMER ITEM / SKU MASTER
# =========================================================

class WarehouseProduct(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_products"
    )
    sku_code = models.CharField(max_length=60)
    product_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)

    UOM_CHOICES = [
        ("PCS", "Pieces"),
        ("BOX", "Boxes"),
        ("KG", "Kilograms"),
        ("LTR", "Litres"),
        ("BAG", "Bags"),
        ("SET", "Sets"),
        ("OTHER", "Other"),
    ]

    uom = models.CharField(max_length=20, choices=UOM_CHOICES, default="PCS")
    hsn_code = models.CharField(max_length=20, blank=True)
    barcode = models.CharField(max_length=100, blank=True)
    length_cm = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    width_cm = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    height_cm = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    weight_kg = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["product_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "sku_code"],
                name="unique_customer_warehouse_sku"
            )
        ]

    def __str__(self):
        return f"{self.sku_code} - {self.product_name}"


# =========================================================
# 5. MATERIAL INWARD / GRN
# =========================================================

class MaterialInward(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("RECEIVED", "Received"),
        ("INSPECTION", "Under Inspection"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    inward_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_inwards"
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="inward_receipts"
    )
    contract = models.ForeignKey(
        WarehouseContract,
        on_delete=models.PROTECT,
        related_name="inward_receipts",
        null=True,
        blank=True
    )
    inward_date = models.DateTimeField()
    vehicle_number = models.CharField(max_length=30, blank=True)
    transporter_name = models.CharField(max_length=150, blank=True)
    driver_name = models.CharField(max_length=150, blank=True)
    driver_phone = models.CharField(max_length=25, blank=True)
    reference_number = models.CharField(max_length=100, blank=True)
    eway_bill_number = models.CharField(max_length=50, blank=True)
    remarks = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="DRAFT"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-inward_date"]

    def __str__(self):
        return self.inward_number


class MaterialInwardLine(models.Model):
    inward = models.ForeignKey(
        MaterialInward,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        WarehouseProduct,
        on_delete=models.PROTECT,
        related_name="inward_lines"
    )
    expected_quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    received_quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    damaged_quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.inward.inward_number} - {self.product}"


# =========================================================
# 6. PALLET MANAGEMENT
# =========================================================

class Pallet(models.Model):
    PALLET_STATUS = [
        ("AVAILABLE", "Available"),
        ("OCCUPIED", "Occupied"),
        ("PARTIAL", "Partially Occupied"),
        ("BLOCKED", "Blocked"),
        ("DAMAGED", "Damaged"),
    ]

    pallet_code = models.CharField(max_length=60, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_pallets",
        null=True,
        blank=True
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="pallets"
    )
    location = models.ForeignKey(
        WarehouseLocation,
        on_delete=models.PROTECT,
        related_name="pallets",
        null=True,
        blank=True
    )
    capacity_kg = models.DecimalField(
        max_digits=12, decimal_places=3, default=0
    )
    status = models.CharField(
        max_length=20, choices=PALLET_STATUS, default="AVAILABLE"
    )
    barcode = models.CharField(max_length=100, blank=True)
    qr_code = models.CharField(max_length=255, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pallet_code"]

    def __str__(self):
        return self.pallet_code


# =========================================================
# 7. INVENTORY BALANCE
# =========================================================

class InventoryBalance(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_inventory"
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="inventory_balances"
    )
    product = models.ForeignKey(
        WarehouseProduct,
        on_delete=models.PROTECT,
        related_name="inventory_balances"
    )
    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="inventory",
        null=True,
        blank=True
    )
    location = models.ForeignKey(
        WarehouseLocation,
        on_delete=models.PROTECT,
        related_name="inventory",
        null=True,
        blank=True
    )
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0
    )
    reserved_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["customer", "product"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "warehouse", "product", "pallet"],
                name="unique_customer_product_pallet_stock"
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=0),
                name="inventory_quantity_nonnegative"
            ),
            models.CheckConstraint(
                condition=Q(reserved_quantity__gte=0),
                name="inventory_reserved_nonnegative"
            ),
        ]

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity

    def __str__(self):
        return f"{self.customer} - {self.product} - {self.quantity}"


# =========================================================
# 8. STOCK MOVEMENT LEDGER
# =========================================================

class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ("INWARD", "Inward"),
        ("PUTAWAY", "Putaway"),
        ("TRANSFER", "Location Transfer"),
        ("PICKING", "Picking"),
        ("DISPATCH", "Dispatch"),
        ("ADJUSTMENT_IN", "Stock Adjustment In"),
        ("ADJUSTMENT_OUT", "Stock Adjustment Out"),
        ("DAMAGE", "Damaged Stock"),
    ]

    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT,
        related_name="stock_movements"
    )
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT,
        related_name="stock_movements"
    )
    product = models.ForeignKey(
        WarehouseProduct, on_delete=models.PROTECT,
        related_name="stock_movements"
    )
    pallet = models.ForeignKey(
        Pallet, on_delete=models.PROTECT,
        null=True, blank=True, related_name="movements"
    )
    from_location = models.ForeignKey(
        WarehouseLocation, on_delete=models.PROTECT,
        null=True, blank=True, related_name="outgoing_movements"
    )
    to_location = models.ForeignKey(
        WarehouseLocation, on_delete=models.PROTECT,
        null=True, blank=True, related_name="incoming_movements"
    )
    movement_type = models.CharField(max_length=25, choices=MOVEMENT_TYPES)
    quantity = models.DecimalField(
        max_digits=14, decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))]
    )
    reference_number = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.movement_type} - {self.product} - {self.quantity}"


# =========================================================
# 9. DISPATCH / OUTWARD
# =========================================================

class DispatchOrder(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING", "Pending"),
        ("PICKING", "Picking"),
        ("PACKING", "Packing"),
        ("READY", "Ready for Dispatch"),
        ("DISPATCHED", "Dispatched"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Cancelled"),
    ]

    dispatch_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="warehouse_dispatches"
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="dispatch_orders"
    )
    contract = models.ForeignKey(
        WarehouseContract,
        on_delete=models.PROTECT,
        related_name="dispatch_orders",
        null=True,
        blank=True
    )
    order_date = models.DateTimeField()
    requested_dispatch_date = models.DateField(null=True, blank=True)
    delivery_address = models.TextField(blank=True)
    contact_person = models.CharField(max_length=150, blank=True)
    contact_phone = models.CharField(max_length=25, blank=True)
    vehicle_number = models.CharField(max_length=30, blank=True)
    transporter_name = models.CharField(max_length=150, blank=True)
    reference_number = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="DRAFT"
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-order_date"]

    def __str__(self):
        return self.dispatch_number


class DispatchOrderLine(models.Model):
    dispatch = models.ForeignKey(
        DispatchOrder,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        WarehouseProduct,
        on_delete=models.PROTECT,
        related_name="dispatch_lines"
    )
    requested_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0
    )
    picked_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0
    )
    dispatched_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0
    )
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.dispatch.dispatch_number} - {self.product}"
