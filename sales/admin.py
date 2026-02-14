from django.contrib import admin
from .models import Customer

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'tax_id', 'customer_type', 'email', 'phone')
    search_fields = ('name', 'tax_id', 'email')
    list_filter = ('customer_type',)
