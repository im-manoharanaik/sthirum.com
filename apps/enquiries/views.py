from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Enquiry

@login_required
def enquiry_list(request):
    qs = Enquiry.objects.select_related("customer", "assigned_to", "service").order_by("-created_at")
    if not request.user.is_superuser and not request.user.groups.filter(name__in=["Admin", "Sales Manager"]).exists():
        qs = qs.filter(assigned_to=request.user)
    return render(request, "enquiries/list.html", {"enquiries": qs})
