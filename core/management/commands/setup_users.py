"""
Management command to setup official Magnus ERP users.

This command creates or updates the official system users:
- alexjut@magnus.com (password: alexjut1030)
- leo@magnus.com (password: leo123)

Both users are superusers with full permissions.

Usage:
    python manage.py setup_users
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Creates or updates official Magnus ERP users'

    def handle(self, *args, **options):
        User = get_user_model()
        
        # Official users configuration
        users_config = [
            {
                'email': 'alexjut@magnus.com',
                'password': 'alexjut1030',
                'username': 'alexjut',
                'description': 'Usuario principal - Alex'
            },
            {
                'email': 'leo@magnus.com',
                'password': 'leo123',
                'username': 'leo',
                'description': 'Usuario secundario - Leo'
            }
        ]
        
        self.stdout.write(self.style.SUCCESS('\n=== Configurando Usuarios Oficiales Magnus ERP ===\n'))
        
        for config in users_config:
            user, created = User.objects.get_or_create(email=config['email'])
            user.set_password(config['password'])
            user.is_superuser = True
            user.is_staff = True
            user.is_active = True
            user.username = config['username']
            user.save()
            
            status = self.style.SUCCESS('✅ CREADO') if created else self.style.WARNING('✅ ACTUALIZADO')
            self.stdout.write(f'{status}: {config["description"]} ({config["email"]})')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Usuarios configurados correctamente\n'))
        self.stdout.write(self.style.SUCCESS('Puedes usar estos usuarios para acceder al sistema:\n'))
        self.stdout.write('  - alexjut@magnus.com / alexjut1030')
        self.stdout.write('  - leo@magnus.com / leo123\n')
