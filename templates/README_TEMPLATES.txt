STHIRUM HTML-only Django template pack

All portal CSS and responsive sidebar JavaScript are embedded in base.html.
No separate CSS or JS files are required by these templates.

Install:
1. Extract the templates/ directory into your Django project root.
2. In settings.py use 'DIRS': [BASE_DIR / 'templates'].
3. Enable django.template.context_processors.request.
4. Put your logo at static/images/sthirum-logo.png.
5. Confirm URL names crm:dashboard, enquiries:list and accounts:logout exist.

Important:
- This pack contains HTML/template scaffolds, not the Django WMS backend.
- Sidebar module links other than Dashboard, Enquiries and Logout are placeholders (#).
- List pages expect the named context variable indicated by each page; forms expect `form`.
- Update table fields to match your real Django models before use.
- Enforce customer data isolation and role permissions in Django views/querysets.
