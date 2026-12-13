
from .models import (
    CompanyProfile,
    WebsiteMenuItem,
    WebsiteSocialLink,
    ServiceCategory,
    HeroSlide,
    AboutSection,
    TeamMember,
    Branch,
    Testimonial,
)


def public_website_data(request):
    company = (
        CompanyProfile.objects
        .filter(is_active=True)
        .order_by("id")
        .first()
    )

    return {
        # Company information
        "website_company": company,

        # Navigation
        "header_menu_items": WebsiteMenuItem.objects.filter(
            location="HEADER",
            is_active=True
        ).order_by("display_order", "id"),

        "footer_menu_items": WebsiteMenuItem.objects.filter(
            location="FOOTER",
            is_active=True
        ).order_by("display_order", "id"),

        # Social media
        "website_social_links": WebsiteSocialLink.objects.filter(
            is_active=True
        ).order_by("display_order", "id"),

        # Homepage content
        "public_services": ServiceCategory.objects.filter(
            is_active=True
        ).order_by("display_order", "name"),

        "public_hero_slides": HeroSlide.objects.filter(
            is_active=True
        ).order_by("display_order", "id"),

        "public_about": AboutSection.objects.filter(
            is_active=True
        ).first(),

        "public_team": TeamMember.objects.filter(
            is_active=True
        ).order_by("display_order", "id"),

        "public_branches": Branch.objects.filter(
            is_active=True
        ).order_by("display_order", "id"),

        "public_testimonials": Testimonial.objects.filter(
            is_active=True
        ).order_by("display_order", "id"),
    }
