# STHIRUM Corporate Website & CRM Starter

Branded Django starter for STHIRUM Warehouse & Logistics Private Limited.

## Included
- Corporate landing page and enquiry form
- Business portal login
- CRM dashboard and enquiry list
- Custom Django user model and teams
- Customer, contact, enquiry, assignment, follow-up, note and attachment models
- MySQL configuration through environment variables
- SMTP configuration through environment variables
- Original supplied logo copied to `static/images/sthirum-logo.jpeg`

## Requirements
- Python 3.12+
- MySQL 8+
- Django 5.2 LTS
- A MySQL development library suitable for your operating system

## Local setup (Windows PowerShell)
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` with your local MySQL database credentials, then:
```powershell
python manage.py check
python manage.py makemigrations accounts customers website enquiries notifications core
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open `http://127.0.0.1:8000/` for the public website and `/portal/login/` for the business portal.

## Important implementation notes
1. The first migration must create `accounts.CustomUser`. Do not migrate the default Django User first.
2. Create Django Groups named `Admin`, `Sales Manager`, `Sales Executive`, `Support Executive` and `Viewer`, then assign granular permissions.
3. The enquiry form currently matches an existing customer by normalized email. For production, add phone-based duplicate review and a customer/contact creation workflow.
4. Add production-grade email notifications, assignment actions, follow-up screens, audit logging, rate limiting, CAPTCHA and upload validation before launch.
5. The CRM navigation includes visual placeholders for modules not yet implemented.
6. The supplied logo is a JPEG with a light background. A transparent PNG/SVG version would be preferable for some header contexts.
7. Replace the sample hero image URL with approved company warehouse photography before production.
8. Configure `DEBUG=False`, a strong `SECRET_KEY`, `ALLOWED_HOSTS`, HTTPS, secure cookies, database backups and static/media serving before deployment.
9. Three.js is reserved in the project structure; the first iteration uses a lightweight corporate hero. Add a 3D scene only after performance and mobile fallback are tested.

## cPanel deployment
- Create a Python application in cPanel.
- Upload the project and install requirements in the cPanel virtual environment.
- Create a MySQL database and database user in cPanel; grant privileges.
- Set environment variables in the hosting application configuration or a protected `.env` file outside public access.
- Configure the Passenger/WSGI entry point to load `config.wsgi.application`.
- Run migrations and `collectstatic` using the cPanel virtual environment.
- Ensure uploaded media is not executable and is served safely.
