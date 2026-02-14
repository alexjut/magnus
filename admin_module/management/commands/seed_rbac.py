"""
Django management command to seed RBAC data.

Creates:
- All permissions for modules (inventory, sales, quotations, accounting, admin)
- System roles (Admin, Gerencia, Ventas, Inventario, Contabilidad)
- Demo users with assigned roles

Usage:
    python manage.py seed_rbac
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from admin_module.models import Permission, Role, RolePermission, UserRole

User = get_user_model()


# Permission structure: module -> section -> actions
PERMISSION_STRUCTURE = {
    'inventory': {
        'dashboard': ['view'],
        'items': ['view', 'create', 'update', 'delete', 'export'],
        'locations': ['view', 'create', 'update', 'delete'],
        'stock': ['view', 'create', 'adjust', 'transfer'],
        'movements': ['view', 'export'],
    },
    'sales': {
        'dashboard': ['view'],
        'customers': ['view', 'create', 'update', 'delete'],
        'orders': ['view', 'create', 'update', 'delete', 'approve'],
    },
    'quotations': {
        'dashboard': ['view'],
        'quotations': ['view', 'create', 'update', 'delete', 'send', 'approve'],
    },
    'accounting': {
        'dashboard': ['view'],
        'chart_of_accounts': ['view', 'create', 'update', 'delete'],
        'journal_entries': ['view', 'create', 'update', 'delete', 'post'],
        'third_parties': ['view', 'create', 'update', 'delete'],
        'cost_centers': ['view', 'create', 'update', 'delete'],
        'budgets': ['view', 'create', 'update', 'delete'],
        'periods': ['view', 'open', 'close'],
        'policies': ['view', 'update'],
    },
    'admin': {
        'users': ['view', 'create', 'update', 'delete', 'reset_password'],
        'roles': ['view', 'create', 'update', 'delete'],
        'permissions': ['view'],
    },
}

# Human-readable names in Spanish
MODULE_NAMES = {
    'inventory': 'Inventario',
    'sales': 'Ventas',
    'quotations': 'Cotizaciones',
    'accounting': 'Contabilidad',
    'admin': 'Administración',
}

SECTION_NAMES = {
    'dashboard': 'Dashboard',
    'items': 'Ítems',
    'locations': 'Ubicaciones',
    'stock': 'Stock',
    'movements': 'Movimientos',
    'customers': 'Clientes',
    'orders': 'Pedidos',
    'quotations': 'Cotizaciones',
    'chart_of_accounts': 'Plan de Cuentas',
    'journal_entries': 'Asientos Contables',
    'third_parties': 'Terceros',
    'cost_centers': 'Centros de Costo',
    'budgets': 'Presupuestos',
    'periods': 'Períodos',
    'policies': 'Políticas',
    'users': 'Usuarios',
    'roles': 'Roles',
    'permissions': 'Permisos',
}

ACTION_NAMES = {
    'view': 'Ver',
    'create': 'Crear',
    'update': 'Actualizar',
    'delete': 'Eliminar',
    'export': 'Exportar',
    'approve': 'Aprobar',
    'adjust': 'Ajustar',
    'transfer': 'Transferir',
    'send': 'Enviar',
    'post': 'Contabilizar',
    'open': 'Abrir',
    'close': 'Cerrar',
    'reset_password': 'Resetear Contraseña',
}


class Command(BaseCommand):
    help = 'Seed RBAC data: permissions, roles, and demo users'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete all existing RBAC data before seeding',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write(self.style.WARNING('Resetting RBAC data...'))
            UserRole.objects.all().delete()
            RolePermission.objects.all().delete()
            Role.objects.all().delete()
            Permission.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ RBAC data reset'))

        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        self.stdout.write(self.style.HTTP_INFO('  Magnus ERP - RBAC Seed'))
        self.stdout.write(self.style.HTTP_INFO('=' * 60))
        self.stdout.write('')

        # Create permissions
        self.create_permissions()
        
        # Create roles
        self.create_roles()
        
        # Create demo users
        self.create_demo_users()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('✓ RBAC seed completed successfully!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write('')
        self.stdout.write('Demo users created:')
        self.stdout.write('  - admin_demo@magnus.com (password: demo123) - Admin')
        self.stdout.write('  - ventas_demo@magnus.com (password: demo123) - Ventas')
        self.stdout.write('  - inventario_demo@magnus.com (password: demo123) - Inventario')
        self.stdout.write('  - contador_demo@magnus.com (password: demo123) - Contabilidad')
        self.stdout.write('')

    def create_permissions(self):
        """Create all permissions from PERMISSION_STRUCTURE"""
        self.stdout.write('Creating permissions...')
        created_count = 0
        
        for module_key, sections in PERMISSION_STRUCTURE.items():
            module_name = MODULE_NAMES.get(module_key, module_key)
            
            for section_key, actions in sections.items():
                section_name = SECTION_NAMES.get(section_key, section_key)
                
                for action in actions:
                    action_name = ACTION_NAMES.get(action, action)
                    code = f"{module_key}.{section_key}.{action}"
                    name = f"{action_name} {section_name} de {module_name}"
                    
                    permission, created = Permission.objects.get_or_create(
                        code=code,
                        defaults={
                            'module_key': module_key,
                            'section_key': section_key,
                            'action': action,
                            'name': name,
                            'description': f'Permite {action_name.lower()} en {section_name} del módulo {module_name}'
                        }
                    )
                    
                    if created:
                        created_count += 1
                        self.stdout.write(f'  ✓ {code}')
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {created_count} permissions'))
        self.stdout.write('')

    def create_roles(self):
        """Create system roles with permissions"""
        self.stdout.write('Creating roles...')
        
        # Admin role - all permissions
        admin_role, created = Role.objects.get_or_create(
            name='Admin',
            defaults={
                'description': 'Administrador con acceso completo al sistema',
                'is_system_role': True
            }
        )
        if created:
            admin_role.permissions.set(Permission.objects.all())
            self.stdout.write('  ✓ Admin (all permissions)')
        
        # Gerencia role - view all
        gerencia_role, created = Role.objects.get_or_create(
            name='Gerencia',
            defaults={
                'description': 'Gerencia con acceso de lectura a todos los módulos',
                'is_system_role': True
            }
        )
        if created:
            view_perms = Permission.objects.filter(action='view')
            gerencia_role.permissions.set(view_perms)
            self.stdout.write('  ✓ Gerencia (view permissions)')
        
        # Ventas role
        ventas_role, created = Role.objects.get_or_create(
            name='Ventas',
            defaults={
                'description': 'Acceso completo a ventas y cotizaciones',
                'is_system_role': True
            }
        )
        if created:
            sales_perms = Permission.objects.filter(module_key__in=['sales', 'quotations'])
            ventas_role.permissions.set(sales_perms)
            self.stdout.write('  ✓ Ventas (sales + quotations)')
        
        # Inventario role
        inventario_role, created = Role.objects.get_or_create(
            name='Inventario',
            defaults={
                'description': 'Acceso completo a inventario',
                'is_system_role': True
            }
        )
        if created:
            inventory_perms = Permission.objects.filter(module_key='inventory')
            inventario_role.permissions.set(inventory_perms)
            self.stdout.write('  ✓ Inventario (inventory)')
        
        # Contabilidad role
        contabilidad_role, created = Role.objects.get_or_create(
            name='Contabilidad',
            defaults={
                'description': 'Acceso completo a contabilidad',
                'is_system_role': True
            }
        )
        if created:
            accounting_perms = Permission.objects.filter(module_key='accounting')
            contabilidad_role.permissions.set(accounting_perms)
            self.stdout.write('  ✓ Contabilidad (accounting)')
        
        self.stdout.write(self.style.SUCCESS('✓ Created 5 system roles'))
        self.stdout.write('')

    def create_demo_users(self):
        """Create demo users with assigned roles"""
        self.stdout.write('Creating demo users...')
        
        demo_users = [
            {
                'email': 'admin_demo@magnus.com',
                'username': 'admin_demo',
                'first_name': 'Admin',
                'last_name': 'Demo',
                'role': 'Admin'
            },
            {
                'email': 'ventas_demo@magnus.com',
                'username': 'ventas_demo',
                'first_name': 'Ventas',
                'last_name': 'Demo',
                'role': 'Ventas'
            },
            {
                'email': 'inventario_demo@magnus.com',
                'username': 'inventario_demo',
                'first_name': 'Inventario',
                'last_name': 'Demo',
                'role': 'Inventario'
            },
            {
                'email': 'contador_demo@magnus.com',
                'username': 'contador_demo',
                'first_name': 'Contador',
                'last_name': 'Demo',
                'role': 'Contabilidad'
            },
        ]
        
        for user_data in demo_users:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                }
            )
            
            if created:
                user.set_password('demo123')
                user.save()
            
            # Assign role
            role = Role.objects.get(name=user_data['role'])
            user_role, ur_created = UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={'is_active': True}
            )
            
            if created or ur_created:
                self.stdout.write(f'  ✓ {user.email} → {role.name}')
        
        self.stdout.write(self.style.SUCCESS('✓ Created 4 demo users'))
        self.stdout.write('')
