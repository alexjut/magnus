from django.db.models import Sum, Q, F, DecimalField, Count
from django.db.models.functions import Coalesce
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import InventoryItem, Product, RawMaterial, StockLedger, InventoryLocation


class StockService:
    @staticmethod
    def add_stock(item, location, quantity, movement_type, reference_type, reference_id, user, description=''):
        """Record a stock movement"""
        entry = StockLedger.objects.create(
            item=item,
            location=location,
            quantity=quantity,
            movement_type=movement_type,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            created_by=user
        )
        return entry

    @staticmethod
    def get_current_stock(item, location, variant=None):
        """Get current stock for an item at a location"""
        queryset = StockLedger.objects.filter(item=item, location=location)
        if variant:
            queryset = queryset.filter(variant=variant)
        
        total = queryset.aggregate(total=Coalesce(Sum('quantity'), 0, output_field=DecimalField()))
        return total['total']


class DashboardService:
    """
    Servicio para calcular KPIs y métricas del dashboard
    """
    
    @staticmethod
    def get_items_with_stock(item_type='sales'):
        """
        Obtiene items con su stock actual anotado
        item_type: 'sales' (productos) o 'raw' (materias primas)
        """
        if item_type == 'sales':
            base_queryset = Product.objects.filter(is_active=True)
        elif item_type == 'raw':
            base_queryset = RawMaterial.objects.filter(is_active=True)
        elif item_type == 'customizable':
            base_queryset = Product.objects.filter(is_active=True, is_customizable=True)
        elif item_type == 'standard':
            base_queryset = Product.objects.filter(is_active=True, is_customizable=False)
        else:
            base_queryset = InventoryItem.objects.filter(is_active=True)
        
        items = base_queryset.annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        
        return items
    
    @staticmethod
    def calculate_inventory_value(item_type='sales'):
        """
        Calcula el valor del inventario en costo y venta
        Retorna: {
            'inventory_value_cost': Decimal,
            'inventory_value_sale': Decimal,
            'potential_margin': Decimal
        }
        """
        items = DashboardService.get_items_with_stock(item_type)
        
        total_cost = Decimal('0.00')
        total_sale = Decimal('0.00')
        
        for item in items:
            stock = item.current_stock or Decimal('0.00')
            total_cost += stock * item.cost
            total_sale += stock * item.sale_price
        
        return {
            'inventory_value_cost': total_cost,
            'inventory_value_sale': total_sale,
            'potential_margin': total_sale - total_cost
        }
    
    @staticmethod
    def get_low_stock_items(item_type='sales'):
        """
        Obtiene items que están por debajo del stock mínimo
        """
        items = DashboardService.get_items_with_stock(item_type)
        low_stock = []
        
        for item in items:
            if item.current_stock <= item.min_stock:
                low_stock.append({
                    'id': str(item.id),
                    'name': item.name,
                    'sku': item.sku,
                    'current_stock': float(item.current_stock),
                    'min_stock': item.min_stock
                })
        
        return low_stock
    
    @staticmethod
    def get_dead_stock(days=60, item_type='sales'):
        """
        Obtiene items con stock pero sin movimientos en N días
        """
        cutoff_date = timezone.now() - timedelta(days=days)
        items = DashboardService.get_items_with_stock(item_type)
        
        dead_stock = []
        dead_stock_value = Decimal('0.00')
        
        for item in items:
            if item.current_stock > 0:
                # Buscar último movimiento
                last_movement = StockLedger.objects.filter(item=item).order_by('-created_at').first()
                
                if not last_movement or last_movement.created_at < cutoff_date:
                    dead_stock.append({
                        'id': str(item.id),
                        'name': item.name,
                        'sku': item.sku,
                        'stock': float(item.current_stock),
                        'value_cost': float(item.current_stock * item.cost),
                        'last_movement': last_movement.created_at.isoformat() if last_movement else None
                    })
                    dead_stock_value += item.current_stock * item.cost
        
        return {
            'items': dead_stock,
            'total_value_cost': dead_stock_value,
            'count': len(dead_stock)
        }
    
    @staticmethod
    def get_top_movers(period_days=30, item_type='sales', limit=5):
        """
        Obtiene los items con más movimientos de salida en el período
        """
        cutoff_date = timezone.now() - timedelta(days=period_days)
        
        # Filtrar por tipo
        if item_type == 'sales':
            item_ids = Product.objects.filter(is_active=True).values_list('id', flat=True)
        else:
            item_ids = RawMaterial.objects.filter(is_active=True).values_list('id', flat=True)
        
        # Movimientos de salida (negativos)
        top_movers = StockLedger.objects.filter(
            item_id__in=item_ids,
            created_at__gte=cutoff_date,
            quantity__lt=0  # Salidas
        ).values(
            'item_id', 'item__name', 'item__sku'
        ).annotate(
            total_quantity=Sum('quantity'),  # Será negativo
            total_value=Sum(F('quantity') * F('item__sale_price'), output_field=DecimalField())
        ).order_by('total_quantity')[:limit]  # Ordenar ascendente (más negativo primero)
        
        result = []
        for mover in top_movers:
            result.append({
                'item_id': str(mover['item_id']),
                'item_name': mover['item__name'],
                'sku': mover['item__sku'],
                'total_quantity': abs(float(mover['total_quantity'])),  # Convertir a positivo
                'total_value': abs(float(mover['total_value'] or 0))
            })
        
        return result
    
    @staticmethod
    def get_slow_movers(period_days=90, item_type='sales', limit=5):
        """
        Obtiene items con stock pero pocos/ningún movimiento
        """
        cutoff_date = timezone.now() - timedelta(days=period_days)
        items = DashboardService.get_items_with_stock(item_type)
        
        slow_movers = []
        
        for item in items:
            if item.current_stock > 0:
                # Contar movimientos en el período
                movement_count = StockLedger.objects.filter(
                    item=item,
                    created_at__gte=cutoff_date
                ).count()
                
                slow_movers.append({
                    'item_id': str(item.id),
                    'item_name': item.name,
                    'sku': item.sku,
                    'current_stock': float(item.current_stock),
                    'movement_count': movement_count,
                    'value_cost': float(item.current_stock * item.cost)
                })
        
        # Ordenar por menor movimientos
        slow_movers.sort(key=lambda x: x['movement_count'])
        
        return slow_movers[:limit]
    
    @staticmethod
    def get_recent_movements(limit=10):
        """
        Obtiene los movimientos más recientes
        """
        movements = StockLedger.objects.select_related(
            'item', 'location', 'created_by'
        ).order_by('-created_at')[:limit]
        
        result = []
        for mov in movements:
            result.append({
                'id': str(mov.id),
                'type': mov.movement_type,
                'item_name': mov.item.name,
                'item_sku': mov.item.sku,
                'location_name': mov.location.name,
                'quantity': float(mov.quantity),
                'description': mov.description,
                'created_at': mov.created_at.isoformat(),
                'created_by': mov.created_by.email if mov.created_by else 'Sistema'
            })
        
        return result
    
    @staticmethod
    def generate_insights(item_type='sales'):
        """
        Genera insights basados en reglas de negocio
        """
        insights = []
        
        # 1. Low stock alert
        low_stock = DashboardService.get_low_stock_items(item_type)
        if len(low_stock) > 0:
            insights.append({
                'type': 'warning',
                'icon': '⚠️',
                'message': f'{len(low_stock)} producto(s) están por debajo del stock mínimo',
                'priority': 'high'
            })
        
        # 2. Dead stock alert
        dead_stock_data = DashboardService.get_dead_stock(days=60, item_type=item_type)
        if dead_stock_data['count'] > 0:
            value_formatted = f"${dead_stock_data['total_value_cost']:,.0f} COP"
            insights.append({
                'type': 'warning',
                'icon': '📦',
                'message': f'{dead_stock_data["count"]} producto(s) sin movimiento en 60 días. Valor: {value_formatted}',
                'priority': 'medium'
            })
        
        # 3. Potential margin info
        value_data = DashboardService.calculate_inventory_value(item_type)
        if value_data['potential_margin'] > 0:
            margin_formatted = f"${value_data['potential_margin']:,.0f} COP"
            insights.append({
                'type': 'info',
                'icon': '💰',
                'message': f'Margen potencial: {margin_formatted} si se vende todo el inventario actual',
                'priority': 'low'
            })
        
        # 4. Top seller this month
        top_movers = DashboardService.get_top_movers(period_days=30, item_type=item_type, limit=1)
        if len(top_movers) > 0:
            top = top_movers[0]
            insights.append({
                'type': 'success',
                'icon': '🔥',
                'message': f'Top ventas del mes: {top["item_name"]} ({int(top["total_quantity"])} unidades)',
                'priority': 'medium'
            })
        
        # 5. Inventory value alert (si es muy alto)
        if value_data['inventory_value_cost'] > 1000000:  # > 1M COP
            value_formatted = f"${value_data['inventory_value_cost']:,.0f} COP"
            insights.append({
                'type': 'info',
                'icon': '📊',
                'message': f'Valor total del inventario: {value_formatted}',
                'priority': 'low'
            })
        
        # Ordenar por prioridad
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        insights.sort(key=lambda x: priority_order[x['priority']])
        
        return insights
    
    @staticmethod
    def get_raw_materials_at_risk():
        """
        Detecta materias primas por debajo del stock mínimo
        Específico para negocio de confección
        """
        materials = RawMaterial.objects.filter(is_active=True).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        
        at_risk = []
        for material in materials:
            if material.current_stock <= material.min_stock:
                at_risk.append({
                    'id': str(material.id),
                    'name': material.name,
                    'sku': material.sku,
                    'current_stock': float(material.current_stock),
                    'min_stock': material.min_stock,
                    'deficit': material.min_stock - float(material.current_stock),
                    'severity': 'HIGH' if material.current_stock == 0 else 'MEDIUM'
                })
        
        return at_risk
    
    @staticmethod
    def get_customizable_products_stats():
        """
        Estadísticas comparativas: productos personalizables vs estándar
        Clave para el negocio de confección personalizada
        """
        # Productos personalizables
        customizable = Product.objects.filter(
            is_active=True,
            is_customizable=True
        ).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        
        # Productos estándar
        standard = Product.objects.filter(
            is_active=True,
            is_customizable=False
        ).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        
        # Calcular totales
        custom_value_cost = sum(p.current_stock * p.cost for p in customizable)
        custom_value_sale = sum(p.current_stock * p.sale_price for p in customizable)
        custom_margin = custom_value_sale - custom_value_cost
        
        standard_value_cost = sum(p.current_stock * p.cost for p in standard)
        standard_value_sale = sum(p.current_stock * p.sale_price for p in standard)
        standard_margin = standard_value_sale - standard_value_cost
        
        # Calcular porcentajes de margen
        custom_margin_pct = (custom_margin / custom_value_cost * 100) if custom_value_cost > 0 else 0
        standard_margin_pct = (standard_margin / standard_value_cost * 100) if standard_value_cost > 0 else 0
        
        return {
            'customizable': {
                'count': customizable.count(),
                'inventory_value_cost': float(custom_value_cost),
                'inventory_value_sale': float(custom_value_sale),
                'margin': float(custom_margin),
                'margin_percentage': float(custom_margin_pct)
            },
            'standard': {
                'count': standard.count(),
                'inventory_value_cost': float(standard_value_cost),
                'inventory_value_sale': float(standard_value_sale),
                'margin': float(standard_margin),
                'margin_percentage': float(standard_margin_pct)
            },
            'comparison': {
                'customizable_margin_advantage': float(custom_margin_pct - standard_margin_pct)
            }
        }
    
    @staticmethod
    def get_production_risks():
        """
        Detecta riesgos de producción para el negocio de confección
        """
        risks = []
        
        # 1. Materias primas en riesgo
        materials_at_risk = DashboardService.get_raw_materials_at_risk()
        if materials_at_risk:
            high_risk = [m for m in materials_at_risk if m['severity'] == 'HIGH']
            medium_risk = [m for m in materials_at_risk if m['severity'] == 'MEDIUM']
            
            if high_risk:
                risks.append({
                    'type': 'MATERIAL_SHORTAGE',
                    'severity': 'HIGH',
                    'message': f'{len(high_risk)} materia(s) prima(s) agotada(s): {", ".join([m["name"] for m in high_risk[:2]])}',
                    'affected_items': len(high_risk),
                    'details': high_risk
                })
            
            if medium_risk:
                risks.append({
                    'type': 'MATERIAL_LOW_STOCK',
                    'severity': 'MEDIUM',
                    'message': f'{len(medium_risk)} materia(s) prima(s) por debajo del mínimo',
                    'affected_items': len(medium_risk),
                    'details': medium_risk
                })
        
        # 2. Productos personalizables sin stock
        customizable_out = Product.objects.filter(
            is_active=True,
            is_customizable=True
        ).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        ).filter(current_stock=0)
        
        if customizable_out.exists():
            risks.append({
                'type': 'CUSTOMIZABLE_OUT_OF_STOCK',
                'severity': 'LOW',
                'message': f'{customizable_out.count()} producto(s) personalizable(s) sin stock base',
                'affected_items': customizable_out.count(),
                'details': [{'name': p.name, 'sku': p.sku} for p in customizable_out[:3]]
            })
        
        # 3. Items con stock muy bajo (< 50% del mínimo)
        critical_stock = Product.objects.filter(is_active=True).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        
        critical_items = []
        for item in critical_stock:
            if 0 < item.current_stock < (item.min_stock * 0.5):
                critical_items.append(item)
        
        if critical_items:
            risks.append({
                'type': 'CRITICAL_STOCK_LEVEL',
                'severity': 'MEDIUM',
                'message': f'{len(critical_items)} producto(s) en nivel crítico (< 50% del mínimo)',
                'affected_items': len(critical_items),
                'details': [{'name': i.name, 'sku': i.sku, 'stock': float(i.current_stock)} for i in critical_items[:3]]
            })
        
        # Ordenar por severidad
        severity_order = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}
        risks.sort(key=lambda x: severity_order[x['severity']])
        
        return risks
