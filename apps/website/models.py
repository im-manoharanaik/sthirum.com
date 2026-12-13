from django.db import models

class CompanyProfile(models.Model):
    company_name = models.CharField(
        max_length=200,
        default="STHIRUM WAREHOUSE & LOGISTICS PRIVATE LIMITED"
    )
    tagline = models.CharField(max_length=255, blank=True)
    about_text = models.TextField(blank=True)

    # Brand assets
    logo = models.ImageField(upload_to="company/", blank=True, null=True)
    footer_logo = models.ImageField(upload_to="company/", blank=True, null=True)
    favicon = models.ImageField(upload_to="company/", blank=True, null=True)

    # Contact details
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    whatsapp_number = models.CharField(max_length=30, blank=True)
    secondary_phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)

    # Header settings
    announcement_text = models.CharField(max_length=255, blank=True)
    show_announcement = models.BooleanField(default=False)
    header_login_text = models.CharField(max_length=60, default="Customer Login")
    header_quote_text = models.CharField(max_length=60, default="Get a Quote")

    # Footer settings
    footer_description = models.TextField(blank=True)
    copyright_text = models.CharField(max_length=255, blank=True)

    # SEO
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    meta_keywords = models.TextField(blank=True)

    # Display
    show_phone_in_topbar = models.BooleanField(default=True)
    show_email_in_topbar = models.BooleanField(default=True)
    show_footer = models.BooleanField(default=True)
    show_floating_contact = models.BooleanField(default=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.company_name

    class Meta:
        verbose_name = "Company Website Profile"
        verbose_name_plural = "Company Website Profile"

class ServiceCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


from django.db import models


class HeroSlide(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="hero/")
    button_text = models.CharField(max_length=60, default="Explore More")
    button_url = models.CharField(max_length=255, default="#services")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.title


class AboutSection(models.Model):
    heading = models.CharField(max_length=200)
    subheading = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to="about/")
    experience_number = models.PositiveIntegerField(default=0)
    experience_label = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.heading


class TeamMember(models.Model):
    name = models.CharField(max_length=150)
    designation = models.CharField(max_length=150)
    photo = models.ImageField(upload_to="team/")
    biography = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    linkedin_url = models.URLField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.name


class Branch(models.Model):
    name = models.CharField(max_length=150)
    branch_code = models.CharField(max_length=30, unique=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    address = models.TextField()
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    image = models.ImageField(upload_to="branches/", blank=True)
    google_maps_url = models.URLField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.name} - {self.city}"


class Testimonial(models.Model):
    customer_name = models.CharField(max_length=150)
    company_name = models.CharField(max_length=150, blank=True)
    designation = models.CharField(max_length=150, blank=True)
    photo = models.ImageField(upload_to="testimonials/", blank=True)
    feedback = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.customer_name

class WebsiteMenuItem(models.Model):
    LOCATION_CHOICES = [
        ("HEADER", "Header Navigation"),
        ("FOOTER", "Footer Navigation"),
    ]

    title = models.CharField(max_length=100)
    url = models.CharField(max_length=255, help_text="Example: /about/ or #services")
    location = models.CharField(
        max_length=10,
        choices=LOCATION_CHOICES,
        default="HEADER"
    )
    display_order = models.PositiveIntegerField(default=0)
    open_new_tab = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["location", "display_order", "title"]

    def __str__(self):
        return f"{self.title} ({self.location})"


class WebsiteSocialLink(models.Model):
    PLATFORM_CHOICES = [
        ("FACEBOOK", "Facebook"),
        ("INSTAGRAM", "Instagram"),
        ("LINKEDIN", "LinkedIn"),
        ("YOUTUBE", "YouTube"),
        ("X", "X / Twitter"),
        ("OTHER", "Other"),
    ]

    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url = models.URLField()
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.get_platform_display()