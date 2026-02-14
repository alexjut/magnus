from rest_framework import serializers
from .models import InventoryLocation, InventoryItem, Product, RawMaterial, InventoryVariant, StockLedger, Category, Color, Size

# --- Attribute Serializers ---
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'sku_prefix', 'description']

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'hex_code', 'sku_code', 'is_common']

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'name', 'sku_code']

# --- Catalog Serializers ---
class InventoryLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryLocation
        fields = '__all__'

class InventoryVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryVariant
        fields = ['id', 'size', 'color', 'sku_variant']

class InventoryItemSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()
    category_details = CategorySerializer(source='category', read_only=True)
    color_details = ColorSerializer(source='color', read_only=True)
    size_details = SizeSerializer(source='size', read_only=True)
    current_stock = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = InventoryItem
        fields = ['id', 'sku', 'name', 'description', 'cost', 'sale_price', 'is_active', 'type', 'category', 'color', 'size', 'category_details', 'color_details', 'size_details', 'current_stock']
        read_only_fields = ['id', 'type', 'current_stock']  # SKU is now writable
        extra_kwargs = {
            'sku': {'required': False, 'allow_blank': True},  # SKU auto-generated if blank
        }

    def get_type(self, obj):
        if hasattr(obj, 'rawmaterial'):
            return 'material'
        if hasattr(obj, 'product'):
            return 'product'
        return 'unknown'

class ProductSerializer(InventoryItemSerializer):
    variants = InventoryVariantSerializer(many=True, read_only=True)
    
    class Meta(InventoryItemSerializer.Meta):
        model = Product
        fields = InventoryItemSerializer.Meta.fields + ['is_sellable', 'is_producible', 'variants']

class RawMaterialSerializer(InventoryItemSerializer):
    class Meta(InventoryItemSerializer.Meta):
        model = RawMaterial
        fields = InventoryItemSerializer.Meta.fields + ['reorder_level', 'lead_time_days']

class StockLedgerSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    
    class Meta:
        model = StockLedger
        fields = '__all__'
        read_only_fields = ('created_by', 'created_at')
