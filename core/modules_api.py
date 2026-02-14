"""
Vista para endpoint de módulos dinámicos del usuario.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_modules(request):
    """
    Retorna módulos y secciones disponibles para el usuario actual.
    Permite cargar menú dinámicamente sin redeploy del frontend.
    """
    user = request.user
    
    modules = [
        {
            "key": "inventory",
            "name": "Inventario",
            "description": "Catálogo de productos, ubicaciones y movimientos de stock",
            "icon": "pi-box",
            "route": "/inventory/dashboard",
            "enabled": True,
            "sections": [
                {"key": "dashboard", "name": "Dashboard", "route": "/inventory/dashboard", "enabled": True},
                {"key": "items", "name": "Catálogo", "route": "/inventory/items", "enabled": True},
                {"key": "locations", "name": "Ubicaciones", "route": "/inventory/locations", "enabled": True},
                {"key": "stock", "name": "Movimientos", "route": "/inventory/stock", "enabled": True}
            ]
        },
        {
            "key": "sales",
            "name": "Ventas",
            "description": "Gestión de clientes y ventas",
            "icon": "pi-shopping-cart",
            "route": "/sales/customers",
            "enabled": True,
            "sections": [
                {"key": "customers", "name": "Clientes", "route": "/sales/customers", "enabled": True}
            ]
        },
        {
            "key": "quotations",
            "name": "Cotizaciones",
            "description": "Creación y seguimiento de cotizaciones",
            "icon": "pi-file",
            "route": "/quotations",
            "enabled": True,
            "sections": []
        },
        {
            "key": "accounting",
            "name": "Contabilidad",
            "description": "Plan de cuentas, asientos, presupuestos y reportes",
            "icon": "pi-book",
            "route": "/contabilidad",
            "enabled": True,
            "sections": [
                {
                    "key": "chart-of-accounts",
                    "name": "Plan de Cuentas",
                    "description": "Catálogo de cuentas contables (PUC)",
                    "icon": "pi-list",
                    "route": "/contabilidad/plan-de-cuentas",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "journal-entries",
                    "name": "Asientos Contables",
                    "description": "Registro de movimientos contables",
                    "icon": "pi-pencil",
                    "route": "/contabilidad/asientos-contables",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "third-parties",
                    "name": "Terceros",
                    "description": "Clientes, proveedores y empleados",
                    "icon": "pi-users",
                    "route": "/contabilidad/terceros",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "cost-centers",
                    "name": "Centros de Costo",
                    "description": "Análisis de rentabilidad por línea",
                    "icon": "pi-chart-pie",
                    "route": "/contabilidad/centros-de-costo",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "policies",
                    "name": "Políticas Contables",
                    "description": "Configuración de criterios NIIF",
                    "icon": "pi-cog",
                    "route": "/contabilidad/politicas",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "periods",
                    "name": "Períodos Contables",
                    "description": "Control de cierres mensuales",
                    "icon": "pi-calendar",
                    "route": "/contabilidad/periodos",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "budgets",
                    "name": "Presupuestos",
                    "description": "Planificación y control presupuestal",
                    "icon": "pi-dollar",
                    "route": "/contabilidad/presupuestos",
                    "enabled": True,
                    "status": "active"
                },
                {
                    "key": "reports",
                    "name": "Reportes Contables",
                    "description": "Balance, P&L, flujo de caja",
                    "icon": "pi-chart-bar",
                    "route": "/contabilidad/reportes",
                    "enabled": False,
                    "status": "coming-soon"
                }
            ]
        }
    ]
    
    return Response({
        "modules": modules,
        "user": {
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_admin": user.is_staff
        }
    })
