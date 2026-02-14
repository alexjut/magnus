from django.core.management.base import BaseCommand
from inventory.models import Category, Color, Size, InventoryLocation

class Command(BaseCommand):
    help = 'Seeds initial data for Categories (Fabrics), Colors, and Sizes'

    def handle(self, *args, **options):
        self.stdout.write("Seeding data...")

        # 1. Categories (Sent by user: "agregemos las telas existentes")
        categories = [
            # Fabrics (Telas)
            {"name": "Tela Algodón", "sku_prefix": "ALG", "description": "100% Cotton"},
            {"name": "Tela Poliéster", "sku_prefix": "POL", "description": "Synthetic fiber"},
            {"name": "Tela Piel de Durazno", "sku_prefix": "PD", "description": "Soft peach skin texture"},
            {"name": "Tela Lino", "sku_prefix": "LIN", "description": "Natural fiber"},
            {"name": "Tela Viscosa", "sku_prefix": "VIS", "description": "Semi-synthetic"},
            {"name": "Tela Seda", "sku_prefix": "SED", "description": "Natural silk"},
            {"name": "Tela Denim", "sku_prefix": "DEN", "description": "Jeans fabric"},
            # Materials
            {"name": "Hilaza", "sku_prefix": "HIL", "description": "Thread/Yarn"},
            {"name": "Botones", "sku_prefix": "BOT", "description": "Buttons"},
            {"name": "Cremalleras", "sku_prefix": "CRE", "description": "Zippers"},
            {"name": "Etiquetas", "sku_prefix": "ETI", "description": "Labels"},
        ]

        for cat_data in categories:
            Category.objects.get_or_create(
                sku_prefix=cat_data['sku_prefix'], 
                defaults={
                    "name": cat_data['name'], 
                    "description": cat_data['description']
                }
            )
        self.stdout.write(f"Processed {len(categories)} categories.")

        # 2. Colors (User: "colores basicos con una bandera de color maS USADOS")
        colors = [
            # Basic / Most Used
            {"name": "Blanco", "hex_code": "#FFFFFF", "sku_code": "BL", "is_common": True},
            {"name": "Negro", "hex_code": "#000000", "sku_code": "NG", "is_common": True},
            {"name": "Gris Jaspe", "hex_code": "#808080", "sku_code": "GJ", "is_common": True},
            {"name": "Azul Marino", "hex_code": "#000080", "sku_code": "AM", "is_common": True},
            {"name": "Rojo", "hex_code": "#FF0000", "sku_code": "RJ", "is_common": True},
            # Others
            {"name": "Verde Militar", "hex_code": "#4B5320", "sku_code": "VM", "is_common": False},
            {"name": "Amarillo", "hex_code": "#FFFF00", "sku_code": "AMAR", "is_common": False},
            {"name": "Naranja", "hex_code": "#FFA500", "sku_code": "NAR", "is_common": False},
            {"name": "Rosado", "hex_code": "#FFC0CB", "sku_code": "ROS", "is_common": False},
            {"name": "Vino tinto", "hex_code": "#800000", "sku_code": "VIN", "is_common": False},
            {"name": "Beige", "hex_code": "#F5F5DC", "sku_code": "BEI", "is_common": False},
            {"name": "Café", "hex_code": "#A52A2A", "sku_code": "CAF", "is_common": False},
        ]

        for col_data in colors:
            Color.objects.get_or_create(
                sku_code=col_data['sku_code'],
                defaults={
                    "name": col_data['name'],
                    "hex_code": col_data['hex_code'],
                    "is_common": col_data['is_common']
                }
            )
        self.stdout.write(f"Processed {len(colors)} colors.")

        # 3. Sizes (User: "TODAS LAS TALLAS EXISTENTES")
        sizes = [
            {"name": "Talla XS", "sku_code": "XS"},
            {"name": "Talla S", "sku_code": "S"},
            {"name": "Talla M", "sku_code": "M"},
            {"name": "Talla L", "sku_code": "L"},
            {"name": "Talla XL", "sku_code": "XL"},
            {"name": "Talla XXL", "sku_code": "XXL"},
            {"name": "Talla XXXL", "sku_code": "3XL"},
            {"name": "Única", "sku_code": "UNI"},
            {"name": "Niño 2", "sku_code": "N2"},
            {"name": "Niño 4", "sku_code": "N4"},
            {"name": "Niño 6", "sku_code": "N6"},
            {"name": "Niño 8", "sku_code": "N8"},
            {"name": "Niño 10", "sku_code": "N10"},
            {"name": "Niño 12", "sku_code": "N12"},
            {"name": "Niño 14", "sku_code": "N14"},
            {"name": "Niño 16", "sku_code": "N16"},
        ]

        for size_data in sizes:
            Size.objects.get_or_create(
                sku_code=size_data['sku_code'],
                defaults={"name": size_data['name']}
            )
        self.stdout.write(f"Processed {len(sizes)} sizes.")

        # 4. Locations (Ensure Warehouse exists)
        InventoryLocation.objects.get_or_create(
            slug='bodega-principal',
            defaults={
                'name': 'Bodega Principal',
                'type': InventoryLocation.LocationType.WAREHOUSE
            }
        )
        InventoryLocation.objects.get_or_create(
            slug='taller-confeccion',
            defaults={
                'name': 'Taller Confección',
                'type': InventoryLocation.LocationType.PRODUCTION
            }
        )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded initial data'))
