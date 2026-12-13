from django.conf import settings
from django.db import models
from apps.customers.models import Customer, CustomerContact
from apps.website.models import ServiceCategory

class Enquiry(models.Model):
    STATUS = [
        ("NEW", "New"), ("ASSIGNED", "Assigned"), ("IN_PROGRESS", "In Progress"),
        ("FOLLOW_UP", "Follow Up"), ("QUOTATION_SENT", "Quotation Sent"),
        ("CONVERTED", "Converted"), ("CLOSED", "Closed"), ("REJECTED", "Rejected"),
    ]
    PRIORITY = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High"), ("URGENT", "Urgent")]
    enquiry_number = models.CharField(max_length=30, unique=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="enquiries")
    contact = models.ForeignKey(CustomerContact, null=True, blank=True, on_delete=models.SET_NULL)
    subject = models.CharField(max_length=200)
    service = models.ForeignKey(ServiceCategory, null=True, blank=True, on_delete=models.SET_NULL)
    description = models.TextField()
    source = models.CharField(max_length=30, default="WEBSITE")
    status = models.CharField(max_length=20, choices=STATUS, default="NEW", db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITY, default="MEDIUM")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_enquiries")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="created_enquiries")
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    next_follow_up = models.DateTimeField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.enquiry_number:
            self.enquiry_number = f"ENQ-{self.created_at:%Y}-{self.pk:06d}"
            type(self).objects.filter(pk=self.pk).update(enquiry_number=self.enquiry_number)

    def __str__(self):
        return self.enquiry_number or self.subject

class EnquiryAssignment(models.Model):
    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name="assignments")
    assigned_from = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assignments_from")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="assignments_received")
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="assignments_made")
    remarks = models.TextField(blank=True)
    assigned_at = models.DateTimeField(auto_now_add=True)

class EnquiryFollowUp(models.Model):
    ACTIVITY_TYPES = [("CALL", "Call"), ("EMAIL", "Email"), ("MEETING", "Meeting"), ("OTHER", "Other")]
    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name="followups")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    activity_type = models.CharField(max_length=10, choices=ACTIVITY_TYPES)
    subject = models.CharField(max_length=200)
    remarks = models.TextField(blank=True)
    follow_up_date = models.DateTimeField(null=True, blank=True)
    next_follow_up_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class EnquiryNote(models.Model):
    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name="notes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class EnquiryAttachment(models.Model):
    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="enquiries/%Y/%m/")
    original_filename = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    uploaded_at = models.DateTimeField(auto_now_add=True)
