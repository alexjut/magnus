from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    """Return current authenticated user info"""
    user = request.user
    return Response({
        "id": str(user.id),
        "email": user.email,
        "is_staff": user.is_staff,
        "groups": list(user.groups.values_list("name", flat=True)),
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def modules(request):
    """
    Return modules and sections accessible to the authenticated user.
    This endpoint is used by the frontend to dynamically render navigation.
    """
    from admin_module.permissions import get_user_permissions
    
    user = request.user
    
    # Get all user permissions
    user_perms = set(get_user_permissions(user))
    
    # Define module structure
    module_structure = {
        'inventory': {
            'name': 'Inventario',
            'icon': 'pi-box',
            'route': '/inventory',
            'sections': {
                'dashboard': {'name': 'Dashboard', 'route': '/inventory/dashboard'},
                'items': {'name': 'Catálogo', 'route': '/inventory/items'},
                'locations': {'name': 'Ubicaciones', 'route': '/inventory/locations'},
                'stock': {'name': 'Stock', 'route': '/inventory/stock'},
                'movements': {'name': 'Movimientos', 'route': '/inventory/movements'},
            }
        },
        'sales': {
            'name': 'Ventas',
            'icon': 'pi-shopping-cart',
            'route': '/sales',
            'sections': {
                'dashboard': {'name': 'Dashboard', 'route': '/sales/dashboard'},
                'customers': {'name': 'Clientes', 'route': '/sales/customers'},
                'orders': {'name': 'Pedidos', 'route': '/sales/orders'},
            }
        },
        'quotations': {
            'name': 'Cotizaciones',
            'icon': 'pi-file-edit',
            'route': '/quotations',
            'sections': {
                'dashboard': {'name': 'Dashboard', 'route': '/quotations/dashboard'},
                'quotations': {'name': 'Cotizaciones', 'route': '/quotations/list'},
            }
        },
        'accounting': {
            'name': 'Contabilidad',
            'icon': 'pi-calculator',
            'route': '/accounting',
            'sections': {
                'dashboard': {'name': 'Dashboard', 'route': '/accounting/dashboard'},
                'chart_of_accounts': {'name': 'Plan de Cuentas', 'route': '/accounting/chart-of-accounts'},
                'journal_entries': {'name': 'Asientos Contables', 'route': '/accounting/journal-entries'},
                'third_parties': {'name': 'Terceros', 'route': '/accounting/third-parties'},
                'cost_centers': {'name': 'Centros de Costo', 'route': '/accounting/cost-centers'},
                'budgets': {'name': 'Presupuestos', 'route': '/accounting/budgets'},
                'periods': {'name': 'Períodos', 'route': '/accounting/periods'},
                'policies': {'name': 'Políticas', 'route': '/accounting/policies'},
            }
        },
        'admin': {
            'name': 'Administración',
            'icon': 'pi-cog',
            'route': '/administracion',
            'sections': {
                'users': {'name': 'Usuarios', 'route': '/administracion/usuarios'},
                'roles': {'name': 'Roles', 'route': '/administracion/roles'},
                'permissions': {'name': 'Permisos', 'route': '/administracion/permisos'},
            }
        },
    }
    
    # Build response with only accessible modules/sections
    accessible_modules = []
    
    for module_key, module_data in module_structure.items():
        # Check if user has any permission in this module
        module_perms = [p for p in user_perms if p.startswith(f"{module_key}.")]
        
        if not module_perms:
            continue  # Skip module if no permissions
        
        # Build sections list
        sections = []
        for section_key, section_data in module_data['sections'].items():
            # Get all actions for this section
            section_perms = [p for p in module_perms if p.startswith(f"{module_key}.{section_key}.")]
            
            if not section_perms:
                continue  # Skip section if no permissions
            
            # Extract actions from permission codes
            actions = [p.split('.')[-1] for p in section_perms]
            
            sections.append({
                'key': section_key,
                'name': section_data['name'],
                'route': section_data['route'],
                'enabled': True,
                'actions': actions
            })
        
        if sections:  # Only include module if it has accessible sections
            accessible_modules.append({
                'key': module_key,
                'name': module_data['name'],
                'icon': module_data['icon'],
                'route': module_data['route'],
                'enabled': True,
                'sections': sections
            })
    
    return Response({'modules': accessible_modules})


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """Health check - returns OK if server is running"""
    return Response({"status": "ok"})

