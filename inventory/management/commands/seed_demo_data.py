from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from inventory.models import (
    InventoryLocation, Product, RawMaterial, StockLedger,
    Category, Color, Size, InventoryItem
)
from decimal import Decimal
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed REAL business data: Confección y merchandising personalizado'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🌱 Iniciando seed de datos REALES del negocio...\n'))
        
        # Get or create admin user
        user = User.objects.filter(is_superuser=True).first()
        if not user:
            user = User.objects.first()
        
        # 1. Locations
        self.stdout.write('📍 Creando ubicaciones...')
        almacen, _ = InventoryLocation.objects.get_or_create(
            slug='almacen-principal',
            defaults={
                'name': 'Almacén Principal',
                'type': 'WAREHOUSE',
                'is_active': True
            }
        )
        
        taller, _ = InventoryLocation.objects.get_or_create(
            slug='taller-produccion',
            defaults={
                'name': 'Taller de Producción',
                'type': 'PRODUCTION',
                'is_active': True
            }
        )
        
        # 2. Categories
        self.stdout.write('🎨 Creando categorías del negocio...')
        cat_camisetas, _ = Category.objects.get_or_create(
            sku_prefix='CAM',
            defaults={'name': 'Camisetas', 'description': 'Camisetas y franelas'}
        )
        
        cat_hoodies, _ = Category.objects.get_or_create(
            sku_prefix='HOO',
            defaults={'name': 'Hoodies', 'description': 'Hoodies y sudaderas'}
        )
        
        cat_chaquetas, _ = Category.objects.get_or_create(
            sku_prefix='CHQ',
            defaults={'name': 'Chaquetas', 'description': 'Chaquetas y rompevientos'}
        )
        
        cat_merchandising, _ = Category.objects.get_or_create(
            sku_prefix='MERC',
            defaults={'name': 'Merchandising', 'description': 'Tazas, banderas, etc'}
        )
        
        cat_materias, _ = Category.objects.get_or_create(
            sku_prefix='MAT',
            defaults={'name': 'Materias Primas', 'description': 'Telas, tintas, insumos'}
        )
        
        # 3. Colors & Sizes (básicos)
        color_blanco, _ = Color.objects.get_or_create(
            sku_code='B',
            defaults={'name': 'Blanco', 'hex_code': '#FFFFFF', 'is_common': True}
        )
        
        color_negro, _ = Color.objects.get_or_create(
            sku_code='N',
            defaults={'name': 'Negro', 'hex_code': '#000000', 'is_common': True}
        )
        
        size_m, _ = Size.objects.get_or_create(
            sku_code='M',
            defaults={'name': 'Mediano'}
        )
        
        size_l, _ = Size.objects.get_or_create(
            sku_code='L',
            defaults={'name': 'Grande'}
        )
        
        # 4. PRODUCTOS DE VENTA - CONFECCIÓN REAL
        self.stdout.write('\n👕 Creando productos REALES del negocio...')
        
        products_data = [
            # CAMISETAS
            {
                'sku': 'CAM-FRA-001',
                'name': 'Camiseta Franela Básica',
                'item_type': InventoryItem.ItemType.STANDARD_PRODUCT,
                'is_customizable': False,
                'cost': 12000,
                'sale_price': 25000,
                'min_stock': 20,
                'category': cat_camisetas,
                'description': 'Franela básica sin estampado'
            },
            {
                'sku': 'CAM-PERS-001',
                'name': 'Camiseta Personalizable',
                'item_type': InventoryItem.ItemType.CUSTOMIZABLE_PRODUCT,
                'is_customizable': True,
                'cost': 15000,
                'sale_price': 35000,
                'min_stock': 15,
                'category': cat_camisetas,
                'description': 'Camiseta personalizable con estampado digital o serigrafía'
            },
            {
                'sku': 'CAM-FUT-001',
                'name': 'Camiseta de Fútbol (Por Encargo)',
                'item_type': InventoryItem.ItemType.SPECIAL_ORDER,
                'is_customizable': True,
                'cost': 30000,
                'sale_price': 65000,
                'min_stock': 5,
                'category': cat_camisetas,
                'description': 'Camiseta deportiva personalizada con número y nombre'
            },
            
            # HOODIES
            {
                'sku': 'HOO-GAP-001',
                'name': 'Hoodie Estilo GAP con Cierre',
                'item_type': InventoryItem.ItemType.STANDARD_PRODUCT,
                'is_customizable': False,
                'cost': 45000,
                'sale_price': 85000,
                'min_stock': 10,
                'category': cat_hoodies,
                'description': 'Hoodie con cierre metálico, estilo GAP'
            },
            {
                'sku': 'HOO-PERS-001',
                'name': 'Hoodie Personalizable',
                'item_type': InventoryItem.ItemType.CUSTOMIZABLE_PRODUCT,
                'is_customizable': True,
                'cost': 50000,
                'sale_price': 95000,
                'min_stock': 8,
                'category': cat_hoodies,
                'description': 'Hoodie personalizable con estampado'
            },
            
            # CHAQUETAS
            {
                'sku': 'CHQ-PROM-001',
                'name': 'Chaqueta de Promoción',
                'item_type': InventoryItem.ItemType.SPECIAL_ORDER,
                'is_customizable': True,
                'cost': 60000,
                'sale_price': 110000,
                'min_stock': 5,
                'category': cat_chaquetas,
                'description': 'Chaqueta para promoción escolar o empresarial'
            },
            {
                'sku': 'CHQ-MOTO-001',
                'name': 'Rompevientos para Moto',
                'item_type': InventoryItem.ItemType.STANDARD_PRODUCT,
                'is_customizable': False,
                'cost': 55000,
                'sale_price': 95000,
                'min_stock': 8,
                'category': cat_chaquetas,
                'description': 'Chaqueta impermeable rompevientos'
            },
            
            # MERCHANDISING
            {
                'sku': 'TAZ-PERS-001',
                'name': 'Taza Personalizada',
                'item_type': InventoryItem.ItemType.CUSTOMIZABLE_PRODUCT,
                'is_customizable': True,
                'cost': 8000,
                'sale_price': 18000,
                'min_stock': 30,
                'category': cat_merchandising,
                'description': 'Taza de cerámica personalizable con sublimación'
            },
            {
                'sku': 'BAND-PERS-001',
                'name': 'Bandera Personalizada',
                'item_type': InventoryItem.ItemType.CUSTOMIZABLE_PRODUCT,
                'is_customizable': True,
                'cost': 15000,
                'sale_price': 35000,
                'min_stock': 15,
                'category': cat_merchandising,
                'description': 'Bandera en tela 90x150cm personalizable'
            },
        ]
        
        products = []
        for data in products_data:
            product, created = Product.objects.get_or_create(
                sku=data['sku'],
                defaults={
                    'name': data['name'],
                    'item_type': data['item_type'],
                    'is_customizable': data['is_customizable'],
                    'cost': Decimal(str(data['cost'])),
                    'sale_price': Decimal(str(data['sale_price'])),
                    'min_stock': data['min_stock'],
                    'category': data['category'],
                    'description': data['description'],
                    'color': color_blanco if 'PERS' in data['sku'] else None,
                    'size': size_m,
                    'is_active': True,
                    'is_sellable': True,
                    'is_producible': data['is_customizable']
                }
            )
            products.append(product)
            if created:
                self.stdout.write(f'  ✓ {product.name} ({product.sku}) - {product.get_item_type_display()}')
        
        # 5. MATERIAS PRIMAS
        self.stdout.write('\n🧵 Creando materias primas...')
        
        materials_data = [
            {
                'sku': 'TEL-ALG-B',
                'name': 'Tela de Algodón Blanca',
                'cost': 25000,
                'unit': 'metro cuadrado',
                'min_stock': 50
            },
            {
                'sku': 'TEL-FRA-N',
                'name': 'Tela Franela Negra',
                'cost': 20000,
                'unit': 'metro cuadrado',
                'min_stock': 30
            },
            {
                'sku': 'TINT-NEG',
                'name': 'Tinta Textil Negra',
                'cost': 35000,
                'unit': 'litro',
                'min_stock': 10
            },
            {
                'sku': 'TINT-AZUL',
                'name': 'Tinta Textil Azul',
                'cost': 35000,
                'unit': 'litro',
                'min_stock': 10
            },
            {
                'sku': 'CIE-MET-L',
                'name': 'Cierre Metálico Grande',
                'cost': 3000,
                'unit': 'unidad',
                'min_stock': 200
            },
            {
                'sku': 'HIL-POL-B',
                'name': 'Hilo Poliéster Blanco',
                'cost': 8000,
                'unit': 'cono',
                'min_stock': 50
            },
        ]
        
        materials = []
        for data in materials_data:
            material, created = RawMaterial.objects.get_or_create(
                sku=data['sku'],
                defaults={
                    'name': data['name'],
                    'item_type': InventoryItem.ItemType.RAW_MATERIAL,
                    'is_customizable': False,
                    'cost': Decimal(str(data['cost'])),
                    'sale_price': Decimal('0.00'),
                    'min_stock': data['min_stock'],
                    'category': cat_materias,
                    'description': f'Materia prima vendida por {data["unit"]}',
                    'is_active': True,
                    'reorder_level': data['min_stock'],
                    'lead_time_days': 7
                }
            )
            materials.append(material)
            if created:
                self.stdout.write(f'  ✓ {material.name} ({material.sku})')
        
        # 6. STOCK INICIAL
        self.stdout.write('\n📦 Asignando stock inicial...')
        
        for product in products:
            # Stock según tipo
            if product.item_type == InventoryItem.ItemType.SPECIAL_ORDER:
                initial_stock = 0  # Pedidos especiales no tienen stock standard
            elif product.is_customizable:
                initial_stock = product.min_stock + 5
            else:
                initial_stock = product.min_stock * 2
            
            if initial_stock > 0:
                StockLedger.objects.get_or_create(
                    item=product,
                    location=almacen,
                    movement_type='ADJUSTMENT',
                    reference_id=f'INIT-{product.sku}',
                    defaults={
                        'quantity': initial_stock,
                        'reference_type': 'Stock Inicial',
                        'description': 'Inventario inicial del negocio',
                        'created_by': user
                    }
                )
                self.stdout.write(f'  ✓ {product.name}: {initial_stock} und')
        
        # Materias primas con stock x2 del mínimo
        for material in materials:
            initial_stock = material.min_stock * 2
            
            StockLedger.objects.get_or_create(
                item=material,
                location=almacen,
                movement_type='ADJUSTMENT',
                reference_id=f'INIT-{material.sku}',
                defaults={
                    'quantity': initial_stock,
                    'reference_type': 'Stock Inicial',
                    'description': 'Inventario inicial de materia prima',
                    'created_by': user
                }
            )
        
        # 7. MOVIMIENTOS DE VENTA (realistas)
        self.stdout.write('\n💸 Creando ventas de ejemplo...')
        
        # Top seller: Camisetas personalizables
        cam_pers = Product.objects.get(sku='CAM-PERS-001')
        StockLedger.objects.create(
            item=cam_pers,
            location=almacen,
            quantity=-18,
            movement_type='SALE',
            reference_type='Venta',
            reference_id=f'VENTA-{uuid.uuid4().hex[:8]}',
            description='Venta camisetas personalizadas',
            created_by=user
        )
        
        # Hoodies GAP
        hoodie = Product.objects.get(sku='HOO-GAP-001')
        StockLedger.objects.create(
            item=hoodie,
            location=almacen,
            quantity=-8,
            movement_type='SALE',
            reference_type='Venta',
            reference_id=f'VENTA-{uuid.uuid4().hex[:8]}',
            description='Venta hoodies estándar',
            created_by=user
        )
        
        # Tazas personalizadas
        taza = Product.objects.get(sku='TAZ-PERS-001')
        StockLedger.objects.create(
            item=taza,
            location=almacen,
            quantity=-12,
            movement_type='SALE',
            reference_type='Venta',
            reference_id=f'VENTA-{uuid.uuid4().hex[:8]}',
            description='Venta tazas personalizadas',
            created_by=user
        )
        
        self.stdout.write(self.style.SUCCESS('\n✅ Seed completado - Negocio de confección personalizada'))
        self.stdout.write(f'   📊 {len(products)} productos creados')
        self.stdout.write(f'   🧵 {len(materials)} materias primas')
        self.stdout.write(f'   📍 2 ubicaciones (Almacén + Taller)')
        self.stdout.write(f'   💼 Tipos: Estándar, Personalizable, Pedido Especial')
        self.stdout.write('\n🎯 Dashboard listo con datos REALES del negocio!')
