from django.core.management.base import BaseCommand
from inventory.models import InventoryItem, InventoryLocation, StockLedger
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Initialize stock for all existing inventory items'

    def add_arguments(self, parser):
        parser.add_argument(
            '--quantity',
            type=int,
            default=10,
            help='Initial stock quantity per item (default: 10)'
        )

    def handle(self, *args, **options):
        quantity = options['quantity']
        
        # Get or create default location
        location, created = InventoryLocation.objects.get_or_create(
            slug='almacen-principal',
            defaults={
                'name': 'Almacén Principal',
                'type': 'WAREHOUSE',
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created location: {location.name}'))
        else:
            self.stdout.write(f'Using existing location: {location.name}')
        
        # Get admin user for created_by (or create system user)
        try:
            user = User.objects.filter(is_superuser=True).first()
            if not user:
                user = User.objects.first()
        except:
            user = None
        
        # Get all items
        items = InventoryItem.objects.all()
        
        if not items.exists():
            self.stdout.write(self.style.WARNING('No items found in database'))
            return
        
        created_count = 0
        skipped_count = 0
        
        for item in items:
            # Check if item already has stock entries
            existing_stock = StockLedger.objects.filter(item=item, location=location).exists()
            
            if existing_stock:
                self.stdout.write(f'Skipping {item.sku} - already has stock entries')
                skipped_count += 1
                continue
            
            # Create initial stock entry
            StockLedger.objects.create(
                item=item,
                location=location,
                quantity=quantity,
                movement_type='ADJUSTMENT',
                reference_type='Initial Stock',
                reference_id='INIT',
                description=f'Initial stock allocation: {quantity} units',
                created_by=user
            )
            
            self.stdout.write(
                self.style.SUCCESS(f'✓ {item.sku} ({item.name}): {quantity} units')
            )
            created_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Stock initialization complete!\n'
                f'   Created: {created_count} entries\n'
                f'   Skipped: {skipped_count} items (already had stock)'
            )
        )
