"""
Signals para crear asientos contables automáticos desde operaciones.

Ejemplos:
- Venta → Asiento de ingreso
- Compra MP → Asiento de activo
- Consumo MP → Asiento de costo
- Gasto → Asiento de gasto
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.utils import timezone

# Importar solo si los módulos existen
try:
    from inventory.models import StockLedger
    INVENTORY_AVAILABLE = True
except ImportError:
    INVENTORY_AVAILABLE = False

from .models import JournalEntry, JournalLine, ChartOfAccounts


@receiver(post_save, sender=StockLedger if INVENTORY_AVAILABLE else type(None))
def create_journal_from_stock_movement(sender, instance, created, **kwargs):
    """
    Crear asiento contable automático cuando hay movimiento de inventario.
    
    SOLO se ejecuta si:
    - Es movimiento nuevo (created=True)
    - No existe ya un asiento vinculado
    - La configuración lo permite (ACCOUNTING_AUTO_JOURNAL=True)
    """
    if not created:
        return
    
    if not getattr(settings, 'ACCOUNTING_AUTO_JOURNAL', False):
        return  # Deshabilitado por configuración
    
    # Evitar duplicados
    if JournalEntry.objects.filter(
        source_module='inventory',
        source_id=instance.id
    ).exists():
        return
    
    # Determinar tipo de asiento según tipo de movimiento
    # StockLedger usa PURCHASE, SALE, PRODUCTION_IN, PRODUCTION_OUT, etc.
    movement_type = instance.movement_type
    
    try:
        # Entradas (IN)
        if movement_type in ['PURCHASE', 'PRODUCTION_IN', 'TRANSFER_IN']:
            _create_purchase_journal(instance)
        # Salidas (OUT)
        elif movement_type in ['SALE', 'PRODUCTION_OUT', 'TRANSFER_OUT']:
            _create_consumption_journal(instance)
    except Exception as e:
        # Log error pero no detener el proceso
        print(f"Error creando asiento automático: {e}")


def _create_purchase_journal(movement):
    """Crear asiento por compra de materia prima o entrada de producto"""
    # Cuentas necesarias
    try:
        # 1440: Inventarios - Materias Primas
        # 1435: Inventarios - Mercancías no fabricadas (Productos)
        if hasattr(movement.item, 'rawmaterial'):
            inventory_account_code = '1440'
        else:
            inventory_account_code = '1435'
            
        inventory_account = ChartOfAccounts.objects.get(code=inventory_account_code)
        payable_account = ChartOfAccounts.objects.get(code='2205')  # Proveedores
    except ChartOfAccounts.DoesNotExist:
        return  # Cuentas no configuradas
    
    # Crear asiento
    entry = JournalEntry.objects.create(
        entry_date=movement.created_at.date() if movement.created_at else timezone.now().date(),
        reference=f"COMP-INV-{movement.id.hex[:8].upper()}",
        description=f"Entrada inventario ({movement.movement_type}) - {movement.item.name}",
        document_type="COMPRA",
        source_module="inventory",
        source_id=movement.id,
        created_by_id=getattr(movement, 'created_by_id', None),
        status='DRAFT'
    )
    
    # Líneas
    # Usamos el costo del item. Si es 0, el asiento quedará en 0 (requiere revisión manual)
    amount = abs(movement.quantity) * movement.item.cost
    
    if amount > 0:
        JournalLine.objects.create(
            journal_entry=entry,
            account=inventory_account,
            debit=amount,
            credit=0,
            description=f"{movement.item.name} x{abs(movement.quantity)}"
        )
        
        JournalLine.objects.create(
            journal_entry=entry,
            account=payable_account,
            debit=0,
            credit=amount,
            description=f"Contrapartida por pagar - {movement.item.name}"
        )


def _create_consumption_journal(movement):
    """Crear asiento por consumo de materia prima o venta de producto (Costo de Ventas)"""
    try:
        # 6140: Costo de Ventas / Consumo
        # 1440/1435: Salida de Inventario
        cost_account = ChartOfAccounts.objects.get(code='6140')
        
        if hasattr(movement.item, 'rawmaterial'):
            inventory_account_code = '1440'
        else:
            inventory_account_code = '1435'
            
        inventory_account = ChartOfAccounts.objects.get(code=inventory_account_code)
    except ChartOfAccounts.DoesNotExist:
        return
    
    entry = JournalEntry.objects.create(
        entry_date=movement.created_at.date() if movement.created_at else timezone.now().date(),
        reference=f"CONS-INV-{movement.id.hex[:8].upper()}",
        description=f"Salida inventario ({movement.movement_type}) - {movement.item.name}",
        document_type="CONSUMO",
        source_module="inventory",
        source_id=movement.id,
        created_by_id=getattr(movement, 'created_by_id', None),
        status='DRAFT'
    )
    
    amount = abs(movement.quantity) * movement.item.cost
    
    if amount > 0:
        JournalLine.objects.create(
            journal_entry=entry,
            account=cost_account,
            debit=amount,
            credit=0,
            description=f"Costo por {movement.item.name}"
        )
        
        JournalLine.objects.create(
            journal_entry=entry,
            account=inventory_account,
            debit=0,
            credit=amount,
            description=f"Baja de inventario - {movement.item.name}"
        )
