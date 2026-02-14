"""
Comando para cargar datos iniciales del módulo contable.

Carga:
- Plan de cuentas (PUC Colombia adaptado)
- Centros de costo Magnus
- Políticas contables NIIF

Uso:
    python manage.py seed_accounting
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounting.models import ChartOfAccounts, CostCenter, AccountingPolicy

User = get_user_model()


class Command(BaseCommand):
    help = 'Carga datos iniciales contables (Plan de Cuentas, Centros de Costo, Políticas)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🚀 Iniciando carga de datos contables...'))
        
        # Cargar en orden
        self.load_chart_of_accounts()
        self.load_cost_centers()
        self.load_accounting_policies()
        
        self.stdout.write(self.style.SUCCESS('✅ Datos contables cargados exitosamente!'))
    
    def load_chart_of_accounts(self):
        """Cargar Plan de Cuentas inicial"""
        self.stdout.write('📊 Cargando Plan de Cuentas...')
        
        accounts = [
            # ACTIVOS (1)
            {'code': '1', 'name': 'ACTIVO', 'type': 'ASSET', 'nature': 'D', 'level': 1},
            {'code': '11', 'name': 'ACTIVO CORRIENTE', 'type': 'ASSET', 'nature': 'D', 'level': 2, 'parent': '1'},
            {'code': '1105', 'name': 'Caja', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '11'},
            {'code': '1110', 'name': 'Bancos', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '11'},
            {'code': '1305', 'name': 'Cuentas por Cobrar Clientes', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '11'},
            {'code': '1435', 'name': 'Inventario - Producto Terminado', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '11'},
            {'code': '1440', 'name': 'Inventario - Materia Prima', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '11'},
            
            {'code': '15', 'name': 'ACTIVO NO CORRIENTE', 'type': 'ASSET', 'nature': 'D', 'level': 2, 'parent': '1'},
            {'code': '1504', 'name': 'Maquinaria y Equipo', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '15'},
            {'code': '1520', 'name': 'Equipos de Cómputo', 'type': 'ASSET', 'nature': 'D', 'level': 3, 'parent': '15'},
            
            # PASIVOS (2)
            {'code': '2', 'name': 'PASIVO', 'type': 'LIABILITY', 'nature': 'C', 'level': 1},
            {'code': '22', 'name': 'PASIVO CORRIENTE', 'type': 'LIABILITY', 'nature': 'C', 'level': 2, 'parent': '2'},
            {'code': '2205', 'name': 'Proveedores Nacionales', 'type': 'LIABILITY', 'nature': 'C', 'level': 3, 'parent': '22'},
            {'code': '2335', 'name': 'Costos y Gastos por Pagar', 'type': 'LIABILITY', 'nature': 'C', 'level': 3, 'parent': '22'},
            {'code': '2365', 'name': 'Retenciones por Pagar', 'type': 'LIABILITY', 'nature': 'C', 'level': 3, 'parent': '22'},
            {'code': '2404', 'name': 'Impuesto sobre las Ventas (IVA)', 'type': 'LIABILITY', 'nature': 'C', 'level': 3, 'parent': '22'},
            {'code': '2408', 'name': 'IVA Descontable', 'type': 'LIABILITY', 'nature': 'D', 'level': 3, 'parent': '22'},
            
            # PATRIMONIO (3)
            {'code': '3', 'name': 'PATRIMONIO', 'type': 'EQUITY', 'nature': 'C', 'level': 1},
            {'code': '3105', 'name': 'Capital Social', 'type': 'EQUITY', 'nature': 'C', 'level': 2, 'parent': '3'},
            {'code': '3605', 'name': 'Utilidades Acumuladas', 'type': 'EQUITY', 'nature': 'C', 'level': 2, 'parent': '3'},
            {'code': '3610', 'name': 'Utilidad del Ejercicio', 'type': 'EQUITY', 'nature': 'C', 'level': 2, 'parent': '3'},
            
            # INGRESOS (4)
            {'code': '4', 'name': 'INGRESOS', 'type': 'INCOME', 'nature': 'C', 'level': 1},
            {'code': '41', 'name': 'INGRESOS OPERACIONALES', 'type': 'INCOME', 'nature': 'C', 'level': 2, 'parent': '4'},
            {'code': '4135', 'name': 'Ventas - Camisetas y Textiles', 'type': 'INCOME', 'nature': 'C', 'level': 3, 'parent': '41'},
            {'code': '4136', 'name': 'Ventas - Mugs y Cerámicas', 'type': 'INCOME', 'nature': 'C', 'level': 3, 'parent': '41'},
            {'code': '4137', 'name': 'Ventas - Personalizados', 'type': 'INCOME', 'nature': 'C', 'level': 3, 'parent': '41'},
            {'code': '4138', 'name': 'Ventas - Tercerización', 'type': 'INCOME', 'nature': 'C', 'level': 3, 'parent': '41'},
            
            # COSTOS (6)
            {'code': '6', 'name': 'COSTOS DE VENTAS', 'type': 'COST', 'nature': 'D', 'level': 1},
            {'code': '61', 'name': 'COSTO DE VENTAS', 'type': 'COST', 'nature': 'D', 'level': 2, 'parent': '6'},
            {'code': '6135', 'name': 'Costo de Ventas - Producción Propia', 'type': 'COST', 'nature': 'D', 'level': 3, 'parent': '61', 'is_variable': True},
            {'code': '6136', 'name': 'Costo de Ventas - Tercerización', 'type': 'COST', 'nature': 'D', 'level': 3, 'parent': '61', 'is_variable': True},
            {'code': '6140', 'name': 'Consumo Materia Prima', 'type': 'COST', 'nature': 'D', 'level': 3, 'parent': '61', 'is_variable': True},
            
            # GASTOS (5)
            {'code': '5', 'name': 'GASTOS', 'type': 'EXPENSE', 'nature': 'D', 'level': 1},
            {'code': '51', 'name': 'GASTOS OPERACIONALES', 'type': 'EXPENSE', 'nature': 'D', 'level': 2, 'parent': '5'},
            {'code': '5105', 'name': 'Gastos de Personal', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '51', 'is_fixed': True},
            {'code': '5110', 'name': 'Honorarios', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '51', 'is_fixed': True},
            {'code': '5120', 'name': 'Arrendamientos', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '51', 'is_fixed': True},
            {'code': '5140', 'name': 'Servicios', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '51', 'is_fixed': True},
            {'code': '5195', 'name': 'Gastos Diversos', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '51'},
            {'code': '5305', 'name': 'Gastos Financieros', 'type': 'EXPENSE', 'nature': 'D', 'level': 3, 'parent': '5'},
        ]
        
        created = 0
        for acc_data in accounts:
            parent_code = acc_data.pop('parent', None)
            is_fixed = acc_data.pop('is_fixed', False)
            is_variable = acc_data.pop('is_variable', False)
            
            account, was_created = ChartOfAccounts.objects.get_or_create(
                code=acc_data['code'],
                defaults={
                    'name': acc_data['name'],
                    'account_type': acc_data['type'],
                    'nature': acc_data['nature'],
                    'level': acc_data['level'],
                    'is_fixed_cost': is_fixed,
                    'is_variable_cost': is_variable,
                }
            )
            
            # Asignar padre si existe
            if parent_code and was_created:
                account.parent = ChartOfAccounts.objects.get(code=parent_code)
                account.save()
            
            if was_created:
                created += 1
        
        self.stdout.write(self.style.SUCCESS(f'  ✅ {created} cuentas creadas'))
    
    def load_cost_centers(self):
        """Cargar Centros de Costo Magnus"""
        self.stdout.write('🎯 Cargando Centros de Costo...')
        
        cost_centers = [
            {'code': 'CC-PROD', 'name': 'Producción Propia', 'category': 'PRODUCCION', 
             'description': 'Producción interna de camisetas, mugs, etc.'},
            {'code': 'CC-TERC', 'name': 'Tercerización', 'category': 'TERCERIZACION',
             'description': 'Pedidos tercerizados (uniformes deportivos, etc.)'},
            {'code': 'CC-PROM', 'name': 'Promocionales', 'category': 'PRODUCCION',
             'description': 'Productos promocionales y eventos'},
            {'code': 'CC-PERSO', 'name': 'Personalización', 'category': 'PRODUCCION',
             'description': 'Servicios de personalización (prom, graduación)'},
            {'code': 'CC-ADMIN', 'name': 'Administrativo', 'category': 'ADMINISTRACION',
             'description': 'Gastos administrativos generales'},
        ]
        
        created = 0
        for cc_data in cost_centers:
            _, was_created = CostCenter.objects.get_or_create(
                code=cc_data['code'],
                defaults={
                    'name': cc_data['name'],
                    'category': cc_data['category'],
                    'description': cc_data['description'],
                }
            )
            if was_created:
                created += 1
        
        self.stdout.write(self.style.SUCCESS(f'  ✅ {created} centros de costo creados'))
    
    def load_accounting_policies(self):
        """Cargar Políticas Contables NIIF"""
        self.stdout.write('📜 Cargando Políticas Contables...')
        
        # Buscar un superuser para asignar
        admin_user = User.objects.filter(is_superuser=True).first()
        if not admin_user:
            self.stdout.write(self.style.WARNING('  ⚠️  No se encontró superuser, omitiendo políticas'))
            return
        
        policies = [
            {
                'key': 'inventory_method',
                'value': 'PROMEDIO',
                'description': 'Método de valoración de inventario según NIIF para PYMES'
            },
            {
                'key': 'revenue_recognition',
                'value': 'FACTURA',
                'description': 'Reconocimiento de ingresos al momento de facturación'
            },
            {
                'key': 'depreciation_method',
                'value': 'LINEA_RECTA',
                'description': 'Método de depreciación de activos fijos'
            },
            {
                'key': 'currency',
                'value': 'COP',
                'description': 'Moneda funcional (Pesos Colombianos)'
            },
        ]
        
        created = 0
        for pol_data in policies:
            _, was_created = AccountingPolicy.objects.get_or_create(
                key=pol_data['key'],
                defaults={
                    'value': pol_data['value'],
                    'description': pol_data['description'],
                    'updated_by': admin_user,
                }
            )
            if was_created:
                created += 1
        
        self.stdout.write(self.style.SUCCESS(f'  ✅ {created} políticas contables creadas'))
