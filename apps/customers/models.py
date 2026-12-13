from django.db import models

class Customer(models.Model):
    CUSTOMER_TYPES = [("BUSINESS", "Business"), ("INDIVIDUAL", "Individual")]
    customer_code = models.CharField(max_length=30, unique=True)
    company_name = models.CharField(max_length=200, blank=True)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES, default="BUSINESS")
    email = models.EmailField(blank=True, db_index=True)
    phone = models.CharField(max_length=25, blank=True, db_index=True)
    alternate_phone = models.CharField(max_length=25, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=12, blank=True)
    country = models.CharField(max_length=80, default="India")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name or self.customer_code

class CustomerContact(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="contacts")
    name = models.CharField(max_length=150)
    designation = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=25, blank=True)
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return self.name
