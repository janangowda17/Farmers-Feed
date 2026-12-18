from django.contrib import admin
from .models import CropPost

@admin.register(CropPost)
class CropPostAdmin(admin.ModelAdmin):
    list_display = ('crop_name', 'farmer', 'price_per_kg', 'district', 'created_at')
    search_fields = ('crop_name', 'district')