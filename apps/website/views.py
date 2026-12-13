from django.shortcuts import render, redirect
from django.contrib import messages

from apps.enquiries.forms import PublicEnquiryForm
from .models import (
    HeroSlide,
    AboutSection,
    ServiceCategory,
    TeamMember,
    Branch,
    Testimonial,
)


def home(request):
    form = PublicEnquiryForm()

    if request.method == "POST":
        form = PublicEnquiryForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you! Your enquiry has been submitted successfully."
            )
            return redirect("website:home")

    context = {
        "slides": HeroSlide.objects.filter(is_active=True),
        "about": AboutSection.objects.filter(is_active=True).first(),
        "services": ServiceCategory.objects.filter(is_active=True),
        "team": TeamMember.objects.filter(is_active=True),
        "branches": Branch.objects.filter(is_active=True),
        "testimonials": Testimonial.objects.filter(is_active=True),
        "form": form,
    }

    return render(request, "website/home.html", context)