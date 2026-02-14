from django.contrib import admin
from .models import InventoryLocation, RawMaterial, Product, InventoryVariant, StockLedger

@admin.register(InventoryLocation)
class InventoryLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'is_active')
    search_fields = ('name', 'slug')

from .models import Category, Color, Size

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku_prefix')
    search_fields = ('name', 'sku_prefix')

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku_code', 'hex_code', 'is_common')
    list_filter = ('is_common',)
    search_fields = ('name', 'sku_code')

@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku_code')
    search_fields = ('name', 'sku_code')

@admin.register(RawMaterial)
class RawMaterialAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'reorder_level', 'lead_time_days')
    search_fields = ('sku', 'name')

class VariantInline(admin.TabularInline):
    model = InventoryVariant
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'is_sellable', 'is_producible')
    search_fields = ('sku', 'name')
    inlines = [VariantInline]

@admin.register(StockLedger)
class StockLedgerAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'movement_type', 'item', 'quantity', 'location', 'created_by')
    list_filter = ('movement_type', 'location', 'created_at')
    search_fields = ('item__name', 'reference_id')
    readonly_fields = ('created_at', 'created_by')

    def has_change_permission(self, request, obj=None):
        return False  # Ledger should be immutable
