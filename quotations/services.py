"""
Servicios de negocio para cotizaciones.
Lógica de negocio separada de views para mejor mantenibilidad.
"""

from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from .models import Quotation, QuotationItem
from inventory.models import Product
from sales.models import Customer


class QuotationService:
    """Servicio para lógica de negocio de cotizaciones"""
    
    @staticmethod
    def create_from_products(customer_id=None, customer_data=None, products_data=None):
        """
        Crear cotización desde lista de productos.
        
        Args:
            customer_id: UUID de cliente registrado (opcional)
            customer_data: Datos de cliente temporal si no hay customer_id
            products_data: Lista de {product_id, quantity}
        
        Returns:
            Quotation instance
        """
        # Crear cotización base
        quotation = Quotation()
        
        # Asignar cliente
        if customer_id:
            quotation.customer_id = customer_id
        else:
            # Cliente temporal
            quotation.customer_name = customer_data.get('customer_name', '')
            quotation.customer_tax_id = customer_data.get('customer_tax_id', '')
            quotation.customer_phone = customer_data.get('customer_phone', '')
            quotation.customer_email = customer_data.get('customer_email', '')
            quotation.customer_address = customer_data.get('customer_address', '')
            quotation.customer_city = customer_data.get('customer_city', '')
        
        quotation.save()  # Genera reference automáticamente
        
        # Crear items desde productos
        for idx, item_data in enumerate(products_data or []):
            product = Product.objects.get(id=item_data['product_id'])
            
            QuotationItem.objects.create(
                quotation=quotation,
                product=product,
                description=product.name,
                quantity=item_data['quantity'],
                unit_price=product.sale_price,
                unit='Unidad',
                order=idx
            )
        
        # Calcular totales
        quotation.calculate_totals()
        
        # Ajustar forma de pago según stock
        quotation.adjust_payment_terms_by_stock()
        
        return quotation
    
    @staticmethod
    def duplicate_quotation(quotation_id):
        """
        Duplicar una cotización existente.
        Útil para re-cotizar a cliente o hacer variaciones.
        """
        original = Quotation.objects.get(id=quotation_id)
        
        # Crear copia de cotización
        new_quotation = Quotation.objects.create(
            customer=original.customer,
            customer_name=original.customer_name,
            customer_tax_id=original.customer_tax_id,
            customer_phone=original.customer_phone,
            customer_email=original.customer_email,
            customer_address=original.customer_address,
            customer_city=original.customer_city,
            payment_terms=original.payment_terms,
            delivery_time=original.delivery_time,
            observations=original.observations,
            iva_percentage=original.iva_percentage
        )
        
        # Copiar items
        for item in original.items.all():
            QuotationItem.objects.create(
                quotation=new_quotation,
                product=item.product,
                description=item.description,
                quantity=item.quantity,
                unit_price=item.unit_price,
                unit=item.unit,
                order=item.order
            )
        
        # Calcular totales
        new_quotation.calculate_totals()
        new_quotation.adjust_payment_terms_by_stock()
        
        return new_quotation
    
    @staticmethod
    def generate_pdf(quotation):
        """
        Generar PDF de cotización.
        Retorna BytesIO buffer con PDF.
        """
        from .pdf_generator import QuotationPDFGenerator
        return QuotationPDFGenerator.generate(quotation)
    
    @staticmethod
    def check_expired_quotations():
        """
        Marcar como vencidas las cotizaciones enviadas que pasaron valid_until.
        Ejecutar diariamente como cron job o celery task.
        """
        from .models import Quotation
        
        expired = Quotation.objects.filter(
            status=Quotation.State.SENT,
            valid_until__lt=timezone.now().date()
        )
        
        count = 0
        for quotation in expired:
            quotation.check_expiration()
            count += 1
        
        return count
