from django.contrib import admin
from .models import Enquiry, EnquiryAssignment, EnquiryFollowUp, EnquiryNote, EnquiryAttachment
admin.site.register(Enquiry)
admin.site.register(EnquiryAssignment)
admin.site.register(EnquiryFollowUp)
admin.site.register(EnquiryNote)
admin.site.register(EnquiryAttachment)
