from django.db import models

class Customer(models.Model):
    CUSTOMER_TYPES = [
        ('RETAIL', 'Minorista'),
        ('WHOLESALE', 'Mayorista'),
    ]

    name = models.CharField(max_length=255)
    tax_id = models.CharField(max_length=50, unique=True, verbose_name="Documento/NIT")
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES, default='RETAIL')
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.tax_id})"
