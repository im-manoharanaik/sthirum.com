from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count
from apps.enquiries.models import Enquiry

@login_required
def dashboard(request):
    qs = Enquiry.objects.all()
    if not request.user.is_superuser and not request.user.groups.filter(name__in=["Admin", "Sales Manager"]).exists():
        qs = qs.filter(assigned_to=request.user)
    counts = {row["status"]: row["total"] for row in qs.values("status").annotate(total=Count("id"))}
    context = {
        "total_enquiries": qs.count(),
        "new_enquiries": counts.get("NEW", 0),
        "pending_enquiries": counts.get("ASSIGNED", 0) + counts.get("IN_PROGRESS", 0) + counts.get("FOLLOW_UP", 0),
        "converted_enquiries": counts.get("CONVERTED", 0),
        "recent_enquiries": qs.select_related("customer", "assigned_to").order_by("-created_at")[:8],
    }
    return render(request, "crm/dashboard.html", context)
