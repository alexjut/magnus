from rest_framework import serializers
from .models import Quotation, QuotationItem
from sales.serializers import CustomerSerializer
from inventory.serializers import ProductSerializer


class QuotationItemSerializer(serializers.ModelSerializer):
    """Serializer para items de cotización"""
    product_details = ProductSerializer(source='product', read_only=True)
    
    class Meta:
        model = QuotationItem
        fields = [
            'id', 'product', 'product_details', 'description', 
            'quantity', 'unit_price', 'line_total', 'unit', 'order'
        ]
        read_only_fields = ['line_total']  # Se calcula automáticamente


class QuotationSerializer(serializers.ModelSerializer):
    """Serializer completo para cotizaciones"""
    customer_details = CustomerSerializer(source='customer', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    customer_display = serializers.CharField(source='get_customer_display', read_only=True)
    items = QuotationItemSerializer(many=True, read_only=True)
    
    # Para crear items junto con la cotización
    items_data = QuotationItemSerializer(many=True, write_only=True, required=False)
    
    class Meta:
        model = Quotation
        fields = [
            # IDs
            'id', 'reference',
            
            # Fechas
            'quotation_date', 'valid_until',
            
            # Cliente
            'customer', 'customer_details', 'customer_display',
            'customer_name', 'customer_tax_id', 'customer_phone',
            'customer_email', 'customer_address', 'customer_city',
            
            # Términos
            'payment_terms', 'delivery_time', 'observations',
            
            # Financiero
            'subtotal', 'iva_percentage', 'iva_amount', 'total_amount',
            
            # Estado
            'status', 'status_display',
            
            # Items
            'items', 'items_data',
            
            # Auditoría
            'created_at', 'created_by', 'sent_at', 'accepted_at', 'rejected_at'
        ]
        read_only_fields = [
            'reference', 'status', 'subtotal', 'iva_amount', 'total_amount',
            'sent_at', 'accepted_at', 'rejected_at'
        ]
        # valid_until is optional - auto-set to +15 days if not provided
    
    def create(self, validated_data):
        """Crear cotización con items"""
        items_data = validated_data.pop('items_data', [])
        
        # Si no se proporciona valid_until, auto-calcularlo
        if 'valid_until' not in validated_data or not validated_data['valid_until']:
            from django.utils import timezone
            from datetime import timedelta
            quotation_date = validated_data.get('quotation_date', timezone.now().date())
            validated_data['valid_until'] = quotation_date + timedelta(days=15)
        
        # Crear cotización
        quotation = Quotation.objects.create(**validated_data)
        
        # Crear items
        for item_data in items_data:
            QuotationItem.objects.create(quotation=quotation, **item_data)
        
        # Calcular totales
        quotation.calculate_totals()
        
        # Ajustar forma de pago según stock
        quotation.adjust_payment_terms_by_stock()
        
        return quotation
    
    def update(self, instance, validated_data):
        """Actualizar cotización"""
        items_data = validated_data.pop('items_data', None)
        
        # Actualizar campos de cotización
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Si se enviaron items, reemplazar todos
        if items_data is not None:
            instance.items.all().delete()
            for item_data in items_data:
                QuotationItem.objects.create(quotation=instance, **item_data)
            
            # Recalcular totales
            instance.calculate_totals()
            instance.adjust_payment_terms_by_stock()
        
        return instance


class QuotationListSerializer(serializers.ModelSerializer):
    """Serializer ligero para listados"""
    customer_display = serializers.CharField(source='get_customer_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Quotation
        fields = [
            'id', 'reference', 'quotation_date', 'valid_until',
            'customer_display', 'total_amount', 
            'status', 'status_display', 'items_count'
        ]
    
    def get_items_count(self, obj):
        return obj.items.count()
