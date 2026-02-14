from django.db import models
from django.core.exceptions import ValidationError


class CompanySettings(models.Model):
    """
    Configuración de la empresa Magnus.
    Solo puede existir UN registro (Singleton pattern).
    """
    
    # Información básica
    name = models.CharField(max_length=200, default="Magnus ERP")
    nit = models.CharField(max_length=50, default="901706753-7")
    address = models.TextField(blank=True)
    
    # Contacto
    phone_1 = models.CharField(max_length=50, default="312 307 3700")
    phone_2 = models.CharField(max_length=50, default="310 863 9670", blank=True)
    email = models.EmailField(default="magnusinova800@gmail.com")
    
    # Información bancaria
    bank_name = models.CharField(max_length=100, default="BANCO COLPATRIA")
    bank_account_type = models.CharField(max_length=50, default="Cuenta Ahorro")
    bank_account_number = models.CharField(max_length=50, default="4532016690")
    
    # Métodos de pago adicionales
    daviplata = models.CharField(max_length=50, default="310 863 9670", blank=True)
    nequi = models.CharField(max_length=50, default="3108639670", blank=True)
    
    # Logo (opcional)
    logo = models.ImageField(upload_to='company/', blank=True, null=True)
    
    # Términos por defecto
    default_payment_terms = models.TextField(
        default="50% anticipo, 50% contra entrega"
    )
    default_delivery_time = models.CharField(
        max_length=200,
        default="Según tiempo de producción (mínimo 20 días, máximo 75 días)"
    )
    
    class Meta:
        verbose_name = "Configuración de Empresa"
        verbose_name_plural = "Configuración de Empresa"
    
    def save(self, *args, **kwargs):
        """Singleton: solo permitir un registro"""
        if not self.pk and CompanySettings.objects.exists():
            raise ValidationError('Solo puede existir una configuración de empresa')
        return super().save(*args, **kwargs)
    
    @classmethod
    def get_settings(cls):
        """Obtener/crear configuración de empresa (Singleton)"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    
    def __str__(self):
        return f"{self.name} - {self.nit}"
