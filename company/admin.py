from django.contrib import admin
from .models import CompanySettings


@admin.register(CompanySettings)
class CompanySettingsAdmin(admin.ModelAdmin):
    """Admin para configuración de empresa"""
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('name', 'nit', 'address')
        }),
        ('Contacto', {
            'fields': ('phone_1', 'phone_2', 'email')
        }),
        ('Información Bancaria', {
            'fields': ('bank_name', 'bank_account_type', 'bank_account_number')
        }),
        ('Métodos de Pago Adicionales', {
            'fields': ('daviplata', 'nequi')
        }),
        ('Términos por Defecto', {
            'fields': ('default_payment_terms', 'default_delivery_time')
        }),
        ('Logo', {
            'fields': ('logo',)
        }),
    )
    
    def has_add_permission(self, request):
        """Solo permitir si no existe configuración"""
        return not CompanySettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        """No permitir eliminar"""
        return False
