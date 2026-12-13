from django.urls import path
from .views import enquiry_list
app_name = "enquiries"
urlpatterns = [path("", enquiry_list, name="list")]
