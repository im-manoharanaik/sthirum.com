from django.contrib import admin
from .models import (
    CompanyProfile,
    HeroSlide,
    AboutSection,
    ServiceCategory,
    TeamMember,
    Branch,
    Testimonial,
    WebsiteMenuItem,
    WebsiteSocialLink,
)


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Company Information", {
            "fields": (
                "company_name",
                "tagline",
                "about_text",
            )
        }),
        ("Branding", {
            "fields": (
                "logo",
                "footer_logo",
                "favicon",
            )
        }),
        ("Contact Information", {
            "fields": (
                "email",
                "phone",
                "secondary_phone",
                "whatsapp_number",
                "address",
            )
        }),
        ("Header Settings", {
            "fields": (
                "announcement_text",
                "show_announcement",
                "header_login_text",
                "header_quote_text",
            )
        }),
        ("Footer Settings", {
            "fields": (
                "footer_description",
                "copyright_text",
            )
        }),
        ("SEO Settings", {
            "fields": (
                "meta_title",
                "meta_description",
                "meta_keywords",
            )
        }),
        ("Display Settings", {
            "fields": (
                "show_phone_in_topbar",
                "show_email_in_topbar",
                "show_footer",
                "show_floating_contact",
                "is_active",
            )
        }),
    )

    def has_add_permission(self, request):
        return not CompanyProfile.objects.exists()


@admin.register(WebsiteMenuItem)
class WebsiteMenuItemAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "location",
        "url",
        "display_order",
        "is_active",
    )
    list_filter = ("location", "is_active")
    search_fields = ("title", "url")
    list_editable = ("display_order", "is_active")


@admin.register(WebsiteSocialLink)
class WebsiteSocialLinkAdmin(admin.ModelAdmin):
    list_display = ("platform", "url", "display_order", "is_active")
    list_filter = ("platform", "is_active")
    list_editable = ("display_order", "is_active")


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "display_order", "is_active")
    list_editable = ("display_order", "is_active")


@admin.register(AboutSection)
class AboutSectionAdmin(admin.ModelAdmin):
    list_display = ("heading", "experience_number", "is_active")
    list_filter = ("is_active",)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "designation", "display_order", "is_active")
    list_editable = ("display_order", "is_active")


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "branch_code", "city", "state", "is_active")
    list_filter = ("state", "is_active")
    search_fields = ("name", "branch_code", "city")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "company_name", "rating", "is_active")
    list_filter = ("rating", "is_active")