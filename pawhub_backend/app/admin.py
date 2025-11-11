from django.contrib import admin
from .models import UserProfile, Category, Pet, Favorite, Payment, Complaint, TermsAndConditions, AdminNotification

admin.site.register(UserProfile)
admin.site.register(Category)
admin.site.register(Pet)
admin.site.register(Favorite)
admin.site.register(Payment)
admin.site.register(Complaint)
admin.site.register(TermsAndConditions)
admin.site.register(AdminNotification)
