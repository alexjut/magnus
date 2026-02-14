from django.db import models
from django.conf import settings
from core.models import AuditModel, SoftDeleteModel
import uuid

# --- Warehouse Domain ---
class InventoryLocation(SoftDeleteModel):
    class LocationType(models.TextChoices):
        WAREHOUSE = 'WAREHOUSE', 'Almacén'
        STORE = 'STORE', 'Tienda'
        PRODUCTION = 'PRODUCTION', 'Piso de Producción'
        SUPPLIER = 'SUPPLIER', 'Proveedor'
        CUSTOMER = 'CUSTOMER', 'Cliente'
        LOSS = 'LOSS', 'Pérdida/Daño'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name='Nombre')
    slug = models.SlugField(unique=True, blank=True, verbose_name='Identificador', help_text='Se genera automáticamente si se deja vacío')
    type = models.CharField(max_length=50, choices=LocationType.choices, default=LocationType.WAREHOUSE, verbose_name='Tipo')
    is_active = models.BooleanField(default=True, verbose_name='Activo')

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug and self.name:
            self.slug = slugify(self.name)
            # Basic collision avoidance could be added here, relying on unique constraint for now
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.type})"

# --- Attributes & Rules ---
class Category(SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='Nombre')
    sku_prefix = models.CharField(max_length=10, unique=True, verbose_name='Prefijo SKU', help_text="Código corto para generación de SKU, ej: 'PD'")
    description = models.TextField(blank=True, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = "Categorías"

    def __str__(self):
        return f"{self.name} ({self.sku_prefix})"

class Color(SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, verbose_name='Nombre')
    hex_code = models.CharField(max_length=7, verbose_name='Código Hex', help_text="#RRGGBB ej: #FF0000")
    sku_code = models.CharField(max_length=10, unique=True, verbose_name='Código SKU', help_text="Código corto para SKU, ej: 'RD'")
    is_common = models.BooleanField(default=False, verbose_name='Color Común', help_text="Marca para colores más usados")

    class Meta:
        verbose_name = 'Color'
        verbose_name_plural = 'Colores'
        ordering = ['-is_common', 'name']

    def __str__(self):
        return f"{self.name} ({self.sku_code})"

class Size(SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, verbose_name='Nombre', help_text="ej: Pequeño, Mediano")
    sku_code = models.CharField(max_length=5, unique=True, verbose_name='Código SKU', help_text="Código corto ej: S, M, XL")
    
    class Meta:
        verbose_name = 'Talla'
        verbose_name_plural = 'Tallas'
        ordering = ['sku_code']

    def __str__(self):
        return f"{self.name} ({self.sku_code})"

# --- Catalog Domain ---
class InventoryItem(SoftDeleteModel):
    class ItemType(models.TextChoices):
        STANDARD_PRODUCT = 'STANDARD_PRODUCT', 'Producto Estándar'
        CUSTOMIZABLE_PRODUCT = 'CUSTOMIZABLE_PRODUCT', 'Producto Personalizable'
        RAW_MATERIAL = 'RAW_MATERIAL', 'Materia Prima'
        SPECIAL_ORDER = 'SPECIAL_ORDER', 'Pedido Especial'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sku = models.CharField(max_length=100, unique=True, help_text="Base SKU", blank=True)
    name = models.CharField(max_length=255, verbose_name='Nombre')
    description = models.TextField(blank=True, verbose_name='Descripción')
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name='Costo por Unidad', help_text="Precio de costo por unidad")
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name='Precio de Venta', help_text="Precio de venta al público")
    min_stock = models.PositiveIntegerField(default=5, verbose_name='Stock Mínimo', help_text="Nivel mínimo de stock para alertas")
    
    # Business Classification
    item_type = models.CharField(
        max_length=50,
        choices=ItemType.choices,
        default=ItemType.STANDARD_PRODUCT,
        verbose_name='Tipo de Item',
        help_text='Clasificación del item según modelo de negocio'
    )
    is_customizable = models.BooleanField(
        default=False,
        verbose_name='Personalizable',
        help_text='Indica si el producto puede ser personalizado/customizado'
    )
    
    # Attributes
    category = models.ForeignKey(Category, related_name='items', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Categoría')
    color = models.ForeignKey(Color, related_name='items', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Color')
    size = models.ForeignKey(Size, related_name='items', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Talla')
    
    is_active = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.sku and self.category:
            # Auto-generate SKU: CATEGORY-COLOR-SIZE-SEQ
            prefix = self.category.sku_prefix
            color_code = self.color.sku_code if self.color else "00"
            size_code = self.size.sku_code if self.size else "UNI" # UNI for Universal/OneSize
            
            # Simple sequence generation
            count = InventoryItem.objects.filter(category=self.category).count() + 1
            self.sku = f"{prefix}-{color_code}-{size_code}-{count:04d}" # e.g. PD-RD-M-0001
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.sku}] {self.name}"

class RawMaterial(InventoryItem):
    reorder_level = models.PositiveIntegerField(default=10)
    lead_time_days = models.PositiveIntegerField(default=7)

    class Meta:
        verbose_name = "Raw Material"

class Product(InventoryItem):
    is_sellable = models.BooleanField(default=True)
    is_producible = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Product"

class InventoryVariant(SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, related_name='variants', on_delete=models.CASCADE)
    size = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=50, blank=True)
    sku_variant = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return f"{self.product.name} - {self.size}/{self.color}"

# --- Stock Domain (Ledger) ---
class StockLedger(AuditModel):
    class MovementType(models.TextChoices):
        PURCHASE = 'PURCHASE', 'Compra (Entrada)'
        PRODUCTION_IN = 'PRODUCTION_IN', 'Producción - Salida (Entrada)'
        PRODUCTION_OUT = 'PRODUCTION_OUT', 'Producción - Consumo (Salida)'
        SALE = 'SALE', 'Venta (Salida)'
        ADJUSTMENT = 'ADJUSTMENT', 'Ajuste (+/-)'
        TRANSFER_IN = 'TRANSFER_IN', 'Transferencia Entrada'
        TRANSFER_OUT = 'TRANSFER_OUT', 'Transferencia Salida'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # What
    item = models.ForeignKey(InventoryItem, related_name='ledger_entries', on_delete=models.PROTECT)
    variant = models.ForeignKey(InventoryVariant, related_name='ledger_entries', on_delete=models.PROTECT, null=True, blank=True)
    
    # Where
    location = models.ForeignKey(InventoryLocation, related_name='ledger_entries', on_delete=models.PROTECT)
    
    # How much (Positive or Negative)
    quantity = models.DecimalField(max_digits=12, decimal_places=2, help_text="Positive for IN, Negative for OUT")
    
    # Context
    movement_type = models.CharField(max_length=50, choices=MovementType.choices)
    reference_type = models.CharField(max_length=100, help_text="e.g. PurchaseOrder, ProductionOrder")
    reference_id = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['item', 'location']),
            models.Index(fields=['variant', 'location']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.movement_type}: {self.quantity} of {self.item} at {self.location}"
