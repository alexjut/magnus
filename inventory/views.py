from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db.models import Sum, DecimalField
from django.db.models.functions import Coalesce

from .models import InventoryLocation, InventoryItem, Product, RawMaterial, StockLedger, Category, Color, Size
from .serializers import (
    InventoryLocationSerializer, 
    InventoryItemSerializer, 
    ProductSerializer, 
    RawMaterialSerializer, 
    StockLedgerSerializer,
    CategorySerializer,
    ColorSerializer,
    SizeSerializer
)
from .services import StockService, DashboardService


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

class ColorViewSet(viewsets.ModelViewSet):
    queryset = Color.objects.all()
    serializer_class = ColorSerializer
    permission_classes = [AllowAny]

class SizeViewSet(viewsets.ModelViewSet):
    queryset = Size.objects.all()
    serializer_class = SizeSerializer
    permission_classes = [AllowAny]

class LocationViewSet(viewsets.ModelViewSet):
    queryset = InventoryLocation.objects.all()
    serializer_class = InventoryLocationSerializer
    lookup_field = 'slug'
    permission_classes = [AllowAny]

class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Polymorphic-ish read-only viewset for all items.
    Used for the main list view.
    """
    queryset = InventoryItem.objects.annotate(
        current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
    ).all()
    serializer_class = InventoryItemSerializer
    permission_classes = [AllowAny]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.annotate(
        current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
    ).all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

class RawMaterialViewSet(viewsets.ModelViewSet):
    queryset = RawMaterial.objects.annotate(
        current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
    ).all()
    serializer_class = RawMaterialSerializer
    permission_classes = [AllowAny]

class StockLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Immutable Ledger. Use actions to create movements.
    """
    queryset = StockLedger.objects.all()
    serializer_class = StockLedgerSerializer
    filterset_fields = ['item', 'location', 'movement_type']
    permission_classes = [AllowAny]

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """
        Returns KPI stats: Total Valuation, Low Stock Items.
        """
        from django.db.models import Sum, F
        
        # 1. Calculate Valuation: Sum(Item.cost * Item.current_stock)
        # Since stock is in Ledger, we need to aggregate.
        # Efficient approach: Get all items, annotate with Stock Sum.
        
        items = InventoryItem.objects.annotate(
            current_stock=Sum('ledger_entries__quantity')
        )
        
        total_valuation = 0
        low_stock_alerts = []
        
        for item in items:
            stock = item.current_stock or 0
            # Calculate value
            total_valuation += float(stock) * float(item.cost)
            
            # Check Low Stock (Polymorphic check for RawMaterial)
            # We need to access the concrete instance to check reorder_level
            # Ideally we select_related or similar, but for logic simplicity:
            if hasattr(item, 'rawmaterial'):
                if stock <= item.rawmaterial.reorder_level:
                    low_stock_alerts.append({
                        'id': item.id,
                        'name': item.name,
                        'sku': item.sku,
                        'stock': stock,
                        'min': item.rawmaterial.reorder_level
                    })
        
        return Response({
            "valuation": total_valuation,
            "low_stock_count": len(low_stock_alerts),
            "low_stock_items": low_stock_alerts[:5] # Top 5 for dashboard
        })

    @action(detail=False, methods=['post'])
    def movement(self, request):
        """
        Generic endpoint to record a movement (Purchase, Sale, etc.)
        """
        data = request.data
        try:
            item = InventoryItem.objects.get(id=data['item_id'])
            location = InventoryLocation.objects.get(id=data['location_id'])
            qty = data['quantity'] # Positive or Negative based on type logic, or passed directly
            
            StockService.add_stock(
                item=item,
                location=location,
                quantity=qty,
                movement_type=data['movement_type'],
                reference_type=data.get('reference_type', 'Manual'),
                reference_id=data.get('reference_id', ''),
                user=request.user,
                description=data.get('description', '')
            )
            return Response({"status": "Movement recorded"}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DashboardViewSet(viewsets.ViewSet):
    """
    Dashboard endpoints para KPIs y métricas de negocio
    """
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'], url_path='summary')
    def summary(self, request):
        """
        GET /api/v1/dashboard/summary/?mode=sales|production
        Retorna KPIs principales del dashboard con métricas específicas de confección
        """
        mode = request.query_params.get('mode', 'sales')
        item_type = 'sales' if mode == 'sales' else 'raw'
        
        # Items totales y ubicaciones activas
        if item_type == 'sales':
            total_items = Product.objects.filter(is_active=True).count()
        else:
            total_items = RawMaterial.objects.filter(is_active=True).count()
        
        active_locations = InventoryLocation.objects.filter(is_active=True).count()
        
        # Valor del inventario
        value_data = DashboardService.calculate_inventory_value(item_type)
        
        # Low stock
        low_stock = DashboardService.get_low_stock_items(item_type)
        
        # Dead stock
        dead_stock_data = DashboardService.get_dead_stock(days=60, item_type=item_type)
        
        # Materias primas en riesgo (específico para confección)
        raw_materials_at_risk = DashboardService.get_raw_materials_at_risk()
        
        # Calcular costo de materias primas
        raw_materials = RawMaterial.objects.filter(is_active=True).annotate(
            current_stock=Coalesce(Sum('ledger_entries__quantity'), 0, output_field=DecimalField())
        )
        raw_material_cost = sum(float(m.current_stock * m.cost) for m in raw_materials)
        
        return Response({
            'total_items': total_items,
            'active_locations': active_locations,
            'inventory_value_cost': float(value_data['inventory_value_cost']),
            'inventory_value_sale': float(value_data['inventory_value_sale']),
            'potential_margin': float(value_data['potential_margin']),
            'raw_material_cost': raw_material_cost,
            'low_stock_count': len(low_stock),
            'raw_materials_at_risk': len(raw_materials_at_risk),
            'dead_stock_count': dead_stock_data['count'],
            'dead_stock_value_cost': float(dead_stock_data['total_value_cost'])
        })
    
    @action(detail=False, methods=['get'], url_path='top-movers')
    def top_movers(self, request):
        """
        GET /api/v1/dashboard/top-movers/?type=sales&period=30d
        Top items por salidas en el período
        """
        item_type = request.query_params.get('type', 'sales')
        period_str = request.query_params.get('period', '30d')
        
        # Parse period (30d, 60d, 90d)
        period_days = int(period_str.replace('d', ''))
        
        top_movers = DashboardService.get_top_movers(
            period_days=period_days,
            item_type=item_type,
            limit=5
        )
        
        return Response(top_movers)
    
    @action(detail=False, methods=['get'], url_path='slow-movers')
    def slow_movers(self, request):
        """
        GET /api/v1/dashboard/slow-movers/?type=sales&period=90d
        Items con poco movimiento
        """
        item_type = request.query_params.get('type', 'sales')
        period_str = request.query_params.get('period', '90d')
        period_days = int(period_str.replace('d', ''))
        
        slow_movers = DashboardService.get_slow_movers(
            period_days=period_days,
            item_type=item_type,
            limit=5
        )
        
        return Response(slow_movers)
    
    @action(detail=False, methods=['get'], url_path='recent-movements')
    def recent_movements(self, request):
        """
        GET /api/v1/dashboard/recent-movements/?limit=10
        Últimos movimientos
        """
        limit = int(request.query_params.get('limit', 10))
        movements = DashboardService.get_recent_movements(limit=limit)
        
        return Response(movements)
    
    @action(detail=False, methods=['get'], url_path='insights')
    def insights(self, request):
        """
        GET /api/v1/dashboard/insights/?type=sales
        Insights basados en reglas de negocio
        """
        item_type = request.query_params.get('type', 'sales')
        insights = DashboardService.generate_insights(item_type=item_type)
        
        return Response({'insights': insights})
    
    @action(detail=False, methods=['get'], url_path='production-risks')
    def production_risks(self, request):
        """
        GET /api/v1/dashboard/production-risks/
        Riesgos de producción específicos para confección personalizada
        """
        risks = DashboardService.get_production_risks()
        
        return Response({
            'risks': risks,
            'total_risks': len(risks),
            'high_severity_count': len([r for r in risks if r['severity'] == 'HIGH']),
            'medium_severity_count': len([r for r in risks if r['severity'] == 'MEDIUM'])
        })
    
    @action(detail=False, methods=['get'], url_path='custom-stats')
    def custom_stats(self, request):
        """
        GET /api/v1/dashboard/custom-stats/
        Estadísticas de productos personalizables vs estándar
        Clave para negocio de confección personalizada
        """
        stats = DashboardService.get_customizable_products_stats()
        
        return Response(stats)
