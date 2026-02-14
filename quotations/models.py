from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from django_fsm import FSMField, transition
from core.models import SoftDeleteModel
from decimal import Decimal

User = get_user_model()


class Quotation(SoftDeleteModel):
    """
    Cotización profesional con cálculo automático de IVA según DIAN Colombia.
    Lógica de pago: Si no hay stock, requiere 50% anticipo para comprar materiales.
    """
    
    class State(models.TextChoices):
        DRAFT = 'DRAFT', 'Borrador'
        SENT = 'SENT', 'Enviada'
        ACCEPTED = 'ACCEPTED', 'Aceptada'
        REJECTED = 'REJECTED', 'Rechazada'
        EXPIRED = 'EXPIRED', 'Vencida'

    # --- Identificación ---
    reference = models.CharField(
        max_length=100, 
        unique=True, 
        blank=True,
        help_text="Auto-generado: COT-2026-0001"
    )
    quotation_date = models.DateField(default=lambda: timezone.now().date())
    # Auto-calculado a +15 días si no se proporciona
    valid_until = models.DateField(
        blank=True,
        null=True,
        help_text="Fecha de vencimiento (por defecto +15 días)"
    )
    
    # --- Cliente ---
    customer = models.ForeignKey(
        'sales.Customer', 
        on_delete=models.PROTECT,
        related_name='quotations',
        null=True,
        blank=True,
        help_text="Cliente registrado en el sistema"
    )
    
    # O datos de cliente temporal (si no está registrado)
    customer_name = models.CharField(max_length=255, blank=True)
    customer_tax_id = models.CharField(max_length=50, blank=True, verbose_name="Cédula/NIT")
    customer_phone = models.CharField(max_length=50, blank=True)
    customer_email = models.EmailField(blank=True)
    customer_address = models.TextField(blank=True)
    customer_city = models.CharField(max_length=100, blank=True)
    
    # --- Términos Comerciales ---
    payment_terms = models.TextField(
        default="50% anticipo, 50% contra entrega",
        verbose_name="Forma de Pago",
        help_text="Se ajusta automáticamente según disponibilidad de stock"
    )
    delivery_time = models.CharField(
        max_length=200,
        default="Según tiempo de producción (mínimo 20 días, máximo 75 días)",
        verbose_name="Tiempo de Entrega"
    )
    observations = models.TextField(
        blank=True,
        verbose_name="Observaciones"
    )
    
    # --- Cálculos Financieros ---
    subtotal = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('0.00'),
        verbose_name="Subtotal sin IVA"
    )
    iva_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('19.00'),
        verbose_name="Porcentaje IVA",
        help_text="DIAN Colombia: 19%"
    )
    iva_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('0.00'),
        verbose_name="Valor IVA"
    )
    total_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('0.00'),
        verbose_name="Total con IVA"
    )
    
    # --- Estado ---
    status = FSMField(default=State.DRAFT, choices=State.choices)
    
    # --- Auditoría ---
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='quotations_created'
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-quotation_date', '-created_at']
        verbose_name = "Cotización"
        verbose_name_plural = "Cotizaciones"

    def __str__(self):
        return f"{self.reference} - {self.get_customer_display()} ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        """Auto-generar referencia si no existe y setear valid_until si no se proporciona"""
        if not self.reference:
            self.reference = self.generate_reference()
        
        # Auto-calcular valid_until si no se proporciona (+15 días)
        if not self.valid_until and self.quotation_date:
            # Asegurar que comparamos fechas con fechas
            q_date = self.quotation_date
            if hasattr(q_date, 'date'):
                q_date = q_date.date()
            self.valid_until = q_date + timedelta(days=15)
        
        super().save(*args, **kwargs)

    def get_customer_display(self):
        """Retorna nombre del cliente (registrado o temporal)"""
        if self.customer:
            return self.customer.name
        return self.customer_name or "Cliente no especificado"

    @classmethod
    def generate_reference(cls):
        """Auto-generar referencia: COT-2026-0001"""
        year = timezone.now().year
        last = cls.objects.filter(
            reference__startswith=f'COT-{year}'
        ).order_by('-reference').first()
        
        if last:
            try:
                num = int(last.reference.split('-')[-1]) + 1
            except (ValueError, IndexError):
                num = 1
        else:
            num = 1
        
        return f'COT-{year}-{num:04d}'

    def calculate_totals(self):
        """
        Calcular subtotal, IVA y total desde items.
        Llamar después de agregar/modificar items.
        """
        items = self.items.all()
        self.subtotal = sum(item.line_total for item in items)
        self.iva_amount = self.subtotal * (self.iva_percentage / Decimal('100'))
        self.total_amount = self.subtotal + self.iva_amount
        self.save()

    def adjust_payment_terms_by_stock(self):
        """
        Ajustar forma de pago según disponibilidad de stock.
        Si algún producto no tiene stock suficiente → 50% anticipo obligatorio
        
        Nota: Como current_stock es un campo anotado, usamos lógica simplificada.
        En producción esto se puede mejorar consultando el stock real.
        """
        # Por ahora usar lógica de pago estándar
        # TODO: Integrar con InventoryService.get_current_stock() cuando sea necesario
        has_insufficient_stock = False
        
        # Usar select_related para evitar N+1 queries y errores de relación
        for item in self.items.select_related('product').all():
            # Solo verificar si el item tiene un producto asociado
            if item.product_id and item.quantity >= 100:  # Simplificado: >= 100 unidades = probablemente sin stock
                has_insufficient_stock = True
                break
        
        if has_insufficient_stock:
            self.payment_terms = "50% anticipo para compra de materiales, 50% contra entrega"
        else:
            self.payment_terms = "50% anticipo, 50% contra entrega"
        
        self.save()

    # --- FSM Transitions ---
    @transition(field=status, source='DRAFT', target='SENT')
    def send(self):
        """Enviar cotización al cliente"""
        self.sent_at = timezone.now()
        self.save()
        # TODO: Enviar email

    @transition(field=status, source='SENT', target='ACCEPTED')
    def accept(self):
        """Aceptar cotización"""
        self.accepted_at = timezone.now()
        self.save()
        # TODO: Crear orden de venta

    @transition(field=status, source='SENT', target='REJECTED')
    def reject(self):
        """Rechazar cotización"""
        self.rejected_at = timezone.now()
        self.save()

    def check_expiration(self):
        """Marcar como vencida si pasó valid_until"""
        if self.status == self.State.SENT and timezone.now().date() > self.valid_until:
            self.status = self.State.EXPIRED
            self.save()


class QuotationItem(models.Model):
    """
    Línea de cotización - Producto cotizado con cantidad y precio.
    Precio se copia al momento de cotizar (no cambia si luego sube en inventario).
    """
    
    quotation = models.ForeignKey(
        Quotation, 
        related_name='items', 
        on_delete=models.CASCADE
    )
    
    # Referencia a producto (opcional, puede ser item personalizado)
    product = models.ForeignKey(
        'inventory.Product',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        help_text="Producto del inventario"
    )
    
    # Datos copiados al momento de cotizar
    description = models.CharField(
        max_length=500,
        verbose_name="Descripción"
    )
    quantity = models.IntegerField(
        default=1,
        verbose_name="Cantidad"
    )
    unit_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name="Valor Unitario"
    )
    line_total = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        verbose_name="Total Línea",
        help_text="quantity × unit_price"
    )
    
    # Unidad de medida
    unit = models.CharField(
        max_length=50,
        default='Unidad',
        verbose_name="Unidad",
        help_text="Unidad, Par, Metro, Caja, etc."
    )
    
    # Orden de visualización
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Item de Cotización"
        verbose_name_plural = "Items de Cotización"

    def __str__(self):
        return f"{self.description} x{self.quantity}"

    def save(self, *args, **kwargs):
        # Calcular line_total automáticamente
        self.line_total = Decimal(str(self.quantity)) * self.unit_price
        super().save(*args, **kwargs)
        
        # Recalcular totales de la cotización
        if self.quotation_id:
            self.quotation.calculate_totals()
