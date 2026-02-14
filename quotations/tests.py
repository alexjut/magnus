"""
Tests para el sistema de cotizaciones Magnus ERP.
Cubre: Modelos, Serializers, Endpoints API, Lógica de negocio.
"""

from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from rest_framework.test import APITestCase
from rest_framework import status

from quotations.models import Quotation, QuotationItem
from inventory.models import Product, Category
from sales.models import Customer


class QuotationModelTestCase(TestCase):
    """Tests para modelo Quotation y QuotationItem"""
    
    def setUp(self):
        # Crear categoría y productos de prueba
        self.category = Category.objects.create(
            name="Camisetas Test",
            sku_prefix="TST"
        )
        
        self.product1 = Product.objects.create(
            name="Camiseta Test 1",
            sku="TST-001",
            sale_price=Decimal('25000.00'),
            cost=Decimal('12000.00')
        )
        
        self.product2 = Product.objects.create(
            name="Hoodie Test 1",
            sku="TST-002",
            sale_price=Decimal('85000.00'),
            cost=Decimal('45000.00')
        )
        
        self.customer = Customer.objects.create(
            name="Cliente Test",
            tax_id="123456789"
        )
    
    def test_quotation_auto_generates_reference(self):
        """Verificar que se auto-genera referencia COT-YYYY-NNNN"""
        quotation = Quotation.objects.create(
            customer=self.customer
        )
        
        year = timezone.now().year
        self.assertTrue(quotation.reference.startswith(f'COT-{year}'))
        self.assertEqual(len(quotation.reference), 13)  # COT-2026-0001
    
    def test_quotation_auto_sets_valid_until(self):
        """Verificar que valid_until se auto-setea a +15 días"""
        quotation = Quotation.objects.create(
            customer=self.customer
        )
        
        expected_date = quotation.quotation_date + timedelta(days=15)
        self.assertEqual(quotation.valid_until, expected_date)
    
    def test_calculate_totals(self):
        """Verificar cálculo de subtotal, IVA y total"""
        quotation = Quotation.objects.create(customer=self.customer)
        
        # Agregar items
        QuotationItem.objects.create(
            quotation=quotation,
            product=self.product1,
            description=self.product1.name,
            quantity=60,
            unit_price=self.product1.sale_price,
            unit='Unidad'
        )
        
        QuotationItem.objects.create(
            quotation=quotation,
            product=self.product2,
            description=self.product2.name,
            quantity=20,
            unit_price=self.product2.sale_price,
            unit='Unidad'
        )
        
        quotation.calculate_totals()
        
        # Verificar cálculos
        expected_subtotal = (60 * 25000) + (20 * 85000)  # 3,200,000
        expected_iva = expected_subtotal * Decimal('0.19')  # 608,000
        expected_total = expected_subtotal + expected_iva  # 3,808,000
        
        self.assertEqual(quotation.subtotal, expected_subtotal)
        self.assertEqual(quotation.iva_amount, expected_iva)
        self.assertEqual(quotation.total_amount, expected_total)
    
    def test_quotation_item_auto_calculates_line_total(self):
        """Verificar que QuotationItem calcula line_total automáticamente"""
        quotation = Quotation.objects.create(customer=self.customer)
        
        item = QuotationItem.objects.create(
            quotation=quotation,
            product=self.product1,
            description="Test Item",
            quantity=10,
            unit_price=Decimal('5000.00'),
            unit='Unidad'
        )
        
        self.assertEqual(item.line_total, Decimal('50000.00'))
    
    def test_adjust_payment_terms_by_stock_insufficient(self):
        """Verificar ajuste de pago cuando NO hay stock suficiente"""
        # Simular stock insuficiente (requiere modificar current_stock)
        # Por ahora solo verificamos que el método existe
        quotation = Quotation.objects.create(customer=self.customer)
        QuotationItem.objects.create(
            quotation=quotation,
            product=self.product1,
            description=self.product1.name,
            quantity=100,  # Más de lo disponible
            unit_price=self.product1.sale_price,
            unit='Unidad'
        )
        
        quotation.adjust_payment_terms_by_stock()
        
        # Debería contener "compra de materiales" si no hay stock
        self.assertIn("materiales", quotation.payment_terms.lower())


class QuotationAPITestCase(APITestCase):
    """Tests para endpoints API de cotizaciones"""
    
    def setUp(self):
        self.category = Category.objects.create(
            name="Test Category",
            sku_prefix="TST"
        )
        
        self.product = Product.objects.create(
            name="Test Product",
            sku="TST-PROD-001",
            sale_price=Decimal('30000.00'),
            cost=Decimal('15000.00')
        )
        
        self.customer = Customer.objects.create(
            name="Test Customer",
            tax_id="987654321"
        )
    
    def test_list_quotations(self):
        """GET /api/v1/quotations/ - Listar cotizaciones"""
        # Crear cotización
        Quotation.objects.create(
            customer=self.customer,
            customer_name="Test",
            total_amount=Decimal('100000.00')
        )
        
        response = self.client.get('/api/v1/quotations/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertIn('reference', response.data[0])
    
    def test_create_quotation(self):
        """POST /api/v1/quotations/ - Crear cotización con items"""
        payload = {
            'customer': str(self.customer.id),
            'items_data': [
                {
                    'product': str(self.product.id),
                    'description': self.product.name,
                    'quantity': 50,
                    'unit_price': str(self.product.sale_price),
                    'unit': 'Unidad'
                }
            ]
        }
        
        response = self.client.post('/api/v1/quotations/', payload, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('reference', response.data)
        self.assertEqual(response.data['status'], 'DRAFT')
        
        # Verificar que se creó el item
        quotation = Quotation.objects.get(reference=response.data['reference'])
        self.assertEqual(quotation.items.count(), 1)
    
    def test_retrieve_quotation(self):
        """GET /api/v1/quotations/{id}/ - Ver detalle de cotización"""
        quotation = Quotation.objects.create(
            customer=self.customer,
            customer_name="Test Customer"
        )
        
        response = self.client.get(f'/api/v1/quotations/{quotation.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['reference'], quotation.reference)
        self.assertIn('items', response.data)
    
    def test_send_quotation(self):
        """POST /api/v1/quotations/{id}/send/ - Enviar cotización"""
        quotation = Quotation.objects.create(
            customer=self.customer,
            customer_name="Test"
        )
        
        response = self.client.post(f'/api/v1/quotations/{quotation.id}/send/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'SENT')
        
        # Verificar cambio de estado
        quotation.refresh_from_db()
        self.assertEqual(quotation.status, Quotation.State.SENT)
        self.assertIsNotNone(quotation.sent_at)
    
    def test_accept_quotation(self):
        """POST /api/v1/quotations/{id}/accept/ - Aceptar cotización"""
        quotation = Quotation.objects.create(
            customer=self.customer,
            status=Quotation.State.SENT  # Debe estar enviada primero
        )
        
        response = self.client.post(f'/api/v1/quotations/{quotation.id}/accept/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'ACCEPTED')
        
        quotation.refresh_from_db()
        self.assertEqual(quotation.status, Quotation.State.ACCEPTED)
        self.assertIsNotNone(quotation.accepted_at)
    
    def test_fsm_invalid_transition(self):
        """Verificar que FSM no permite transiciones inválidas"""
        quotation = Quotation.objects.create(
            customer=self.customer,
            status=Quotation.State.DRAFT
        )
        
        # No se puede aceptar si no está enviada
        response = self.client.post(f'/api/v1/quotations/{quotation.id}/accept/')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class QuotationServiceTestCase(TestCase):
    """Tests para QuotationService (lógica de negocio)"""
    
    def setUp(self):
        self.category = Category.objects.create(
            name="Service Test",
            sku_prefix="SVC"
        )
        
        self.product = Product.objects.create(
            name="Service Product",
            sku="SVC-001",
            sale_price=Decimal('50000.00'),
            cost=Decimal('25000.00')
        )
    
    def test_create_from_products(self):
        """Verificar QuotationService.create_from_products()"""
        from quotations.services import QuotationService
        
        customer_data = {
            'customer_name': 'New Customer',
            'customer_tax_id': '111222333',
            'customer_phone': '300 123 4567',
            'customer_city': 'Bogotá'
        }
        
        products_data = [
            {'product_id': str(self.product.id), 'quantity': 30}
        ]
        
        quotation = QuotationService.create_from_products(
            customer_data=customer_data,
            products_data=products_data
        )
        
        self.assertIsNotNone(quotation.reference)
        self.assertEqual(quotation.customer_name, 'New Customer')
        self.assertEqual(quotation.items.count(), 1)
        
        # Verificar cálculos
        self.assertEqual(quotation.subtotal, 30 * 50000)
        self.assertEqual(quotation.iva_amount, (30 * 50000) * Decimal('0.19'))


def run_quotation_tests():
    """Función helper para ejecutar todos los tests de cotizaciones"""
    import sys
    from io import StringIO
    from django.core.management import call_command
    
    out = StringIO()
    call_command('test', 'quotations', stdout=out)
    result = out.getvalue()
    return result
