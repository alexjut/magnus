"""
Tests para endpoints del inventario y dashboard de Magnus ERP.

Estos tests verifican que:
1. Los endpoints del inventario respondan correctamente
2. Se puedan crear productos y materias primas
3. El dashboard retorne KPIs realistas
4. Los movimientos de stock funcionen

Ejecutar con:
    python3 manage.py test inventory.tests
    
O con pytest:
    pytest inventory/tests.py -v
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from decimal import Decimal

from inventory.models import (
    InventoryLocation, Category, Color, Size,
    Product, RawMaterial, StockLedger, InventoryItem
)

User = get_user_model()


class InventoryEndpointsTestCase(TestCase):
    """Tests para endpoints del inventario"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.client = APIClient()
        
        # Crear usuario de prueba
        self.user = User.objects.create_superuser(
            email='test@magnus.com',
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        # Crear datos básicos
        self.location = InventoryLocation.objects.create(
            name='Bodega Test',
            type='WAREHOUSE'
        )
        
        self.category = Category.objects.create(
            name='Camisetas Test',
            sku_prefix='TST'
        )
        
        self.color = Color.objects.create(
            name='Negro Test',
            sku_code='NEG'
        )
        
        self.size = Size.objects.create(
            name='Medium Test',
            sku_code='M'
        )

    def test_locations_endpoint_get(self):
        """Test GET /api/v1/inventory/locations/"""
        response = self.client.get('/api/v1/inventory/locations/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Bodega Test')

    def test_categories_endpoint_get(self):
        """Test GET /api/v1/inventory/categories/"""
        response = self.client.get('/api/v1/inventory/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_colors_endpoint_get(self):
        """Test GET /api/v1/inventory/colors/"""
        response = self.client.get('/api/v1/inventory/colors/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_sizes_endpoint_get(self):
        """Test GET /api/v1/inventory/sizes/"""
        response = self.client.get('/api/v1/inventory/sizes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_products_endpoint_get(self):
        """Test GET /api/v1/inventory/products/"""
        # Crear un producto primero
        Product.objects.create(
            sku='TST-PROD-001',
            name='Producto Test',
            category=self.category,
            cost=Decimal('10000'),
            sale_price=Decimal('20000'),
            item_type=InventoryItem.ItemType.STANDARD_PRODUCT
        )
        
        response = self.client.get('/api/v1/inventory/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_raw_materials_endpoint_get(self):
        """Test GET /api/v1/inventory/raw-materials/"""
        # Crear una materia prima
        RawMaterial.objects.create(
            sku='TST-MAT-001',
            name='Materia Prima Test',
            category=self.category,
            cost=Decimal('5000'),
            item_type=InventoryItem.ItemType.RAW_MATERIAL,
            reorder_level=10,
            lead_time_days=7
        )
        
        response = self.client.get('/api/v1/inventory/raw-materials/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_create_product_post(self):
        """Test POST /api/v1/inventory/products/ - Crear producto"""
        data = {
            'sku': 'TST-NEW-001',
            'name': 'Nuevo Producto',
            'category': self.category.id,
            'cost': '15000',
            'sale_price': '30000',
            'item_type': 'STANDARD_PRODUCT',
            'min_stock': 10
        }
        
        response = self.client.post('/api/v1/inventory/products/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['sku'], 'TST-NEW-001')
        self.assertEqual(response.data['name'], 'Nuevo Producto')

    def test_create_raw_material_post(self):
        """Test POST /api/v1/inventory/raw-materials/ - Crear materia prima"""
        data = {
            'sku': 'TST-MAT-NEW',
            'name': 'Nueva Materia Prima',
            'category': self.category.id,
            'cost': '8000',
            'item_type': 'RAW_MATERIAL',
            'reorder_level': 20,
            'lead_time_days': 5
        }
        
        response = self.client.post('/api/v1/inventory/raw-materials/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['sku'], 'TST-MAT-NEW')

    def test_stock_ledger_endpoint_get(self):
        """Test GET /api/v1/inventory/stock/ - Listar movimientos"""
        # Crear un producto y un movimiento
        product = Product.objects.create(
            sku='TST-STK-001',
            name='Producto Stock Test',
            category=self.category,
            cost=Decimal('10000'),
            sale_price=Decimal('20000'),
            item_type=InventoryItem.ItemType.STANDARD_PRODUCT
        )
        
        StockLedger.objects.create(
            item=product,
            location=self.location,
            quantity=Decimal('50'),
            movement_type='PURCHASE',
            reference_type='Test',
            reference_id='TEST-001',
            description='Stock inicial test',
            created_by=self.user
        )
        
        response = self.client.get('/api/v1/inventory/stock/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)


class DashboardEndpointsTestCase(TestCase):
    """Tests para endpoints del dashboard"""
    
    def setUp(self):
        """Configuración inicial"""
        self.client = APIClient()
        
        # Crear usuario
        self.user = User.objects.create_superuser(
            email='dash@magnus.com',
            username='dashuser',
            password='dashpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        # Crear ubicación
        self.location = InventoryLocation.objects.create(
            name='Bodega Dashboard',
            type='WAREHOUSE'
        )
        
        # Crear categoría
        self.category = Category.objects.create(
            name='Dashboard Cat',
            sku_prefix='DSH'
        )
        
        # Crear producto con stock
        self.product = Product.objects.create(
            sku='DSH-001',
            name='Producto Dashboard',
            category=self.category,
            cost=Decimal('10000'),
            sale_price=Decimal('25000'),
            item_type=InventoryItem.ItemType.STANDARD_PRODUCT
        )
        
        # Crear movimiento de stock
        StockLedger.objects.create(
            item=self.product,
            location=self.location,
            quantity=Decimal('100'),
            movement_type='PURCHASE',
            reference_type='Initial',
            reference_id='DASH-INIT',
            description='Stock inicial dashboard',
            created_by=self.user
        )
        
        # Crear venta
        StockLedger.objects.create(
            item=self.product,
            location=self.location,
            quantity=Decimal('-20'),
            movement_type='SALE',
            reference_type='Sale',
            reference_id='DASH-SALE',
            description='Venta test dashboard',
            created_by=self.user
        )

    def test_dashboard_summary_endpoint(self):
        """Test GET /api/v1/inventory/dashboard/summary/ - KPIs principales"""
        response = self.client.get('/api/v1/inventory/dashboard/summary/')
        
        # Verificar que responda OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verificar que tenga las claves esperadas
        self.assertIn('inventory_value_cost', response.data)
        self.assertIn('inventory_value_sale', response.data)
        self.assertIn('potential_margin', response.data)
        
        # Verificar que los valores sean mayores que 0
        self.assertGreater(float(response.data['inventory_value_cost']), 0)
        self.assertGreater(float(response.data['inventory_value_sale']), 0)

    def test_dashboard_insights_endpoint(self):
        """Test GET /api/v1/inventory/dashboard/insights/ - Insights y alertas"""
        response = self.client.get('/api/v1/inventory/dashboard/insights/')
        
        # Verificar que responda OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # La respuesta debe ser un dict con clave 'insights'
        self.assertIn('insights', response.data)
        self.assertIsInstance(response.data['insights'], list)

    def test_dashboard_recent_movements(self):
        """Test GET /api/v1/inventory/stock/?limit=10 - Movimientos recientes"""
        response = self.client.get('/api/v1/inventory/stock/?limit=10')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)  # Al menos 2 movimientos


class InventoryIntegrationTestCase(TestCase):
    """Tests de integración end-to-end"""
    
    def setUp(self):
        """Setup completo con seed data"""
        self.client = APIClient()
        
        # Crear usuario
        self.user = User.objects.create_superuser(
            email='integration@magnus.com',
            username='integuser',
            password='integ123'
        )
        self.client.force_authenticate(user=self.user)
        
        # Ejecutar seed (simulado - solo crear lo básico)
        self.location = InventoryLocation.objects.create(
            name='Bodega Principal',
            type='WAREHOUSE'
        )
        
        self.category = Category.objects.create(
            name='Camisetas',
            sku_prefix='CAM'
        )
        
        self.color = Color.objects.create(
            name='Negro',
            sku_code='NEG'
        )
        
        self.size = Size.objects.create(
            name='Medium',
            sku_code='M'
        )

    def test_full_product_workflow(self):
        """Test workflow completo: Crear producto → Agregar stock → Vender"""
        
        # 1. Crear producto
        product_data = {
            'sku': 'INT-CAM-001',
            'name': 'Camiseta Integración',
            'category': self.category.id,
            'color': self.color.id,
            'size': self.size.id,
            'cost': '12000',
            'sale_price': '30000',
            'item_type': 'STANDARD_PRODUCT',
            'min_stock': 10
        }
        
        response = self.client.post('/api/v1/inventory/products/', product_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product_id = response.data['id']
        
        # 2. Verificar que aparece en el listado
        response = self.client.get('/api/v1/inventory/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        skus = [p['sku'] for p in response.data]
        self.assertIn('INT-CAM-001', skus)
        
        # 3. Agregar stock
        product = Product.objects.get(id=product_id)
        StockLedger.objects.create(
            item=product,
            location=self.location,
            quantity=Decimal('50'),
            movement_type='PURCHASE',
            reference_type='Purchase',
            reference_id='INT-001',
            description='Compra inicial',
            created_by=self.user
        )
        
        # 4. Simular venta
        StockLedger.objects.create(
            item=product,
            location=self.location,
            quantity=Decimal('-10'),
            movement_type='SALE',
            reference_type='Sale',
            reference_id='INT-SALE-001',
            description='Venta test',
            created_by=self.user
        )
        
        # 5. Verificar movimientos en el ledger
        response = self.client.get(f'/api/v1/inventory/stock/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)
        
        # 6. Verificar que el dashboard refleje los cambios
        response = self.client.get('/api/v1/inventory/dashboard/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(float(response.data['inventory_value_cost']), 0)
