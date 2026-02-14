#!/bin/bash
# Script para detener todos los servidores

echo "🛑 Deteniendo todos los servidores..."

# Matar Python/Django
pkill -9 -f "python.*manage.py runserver"
pkill -9 -f "python3.*manage.py runserver"

# Matar Node/Angular  
pkill -9 -f "ng serve"
pkill -9 -f "node.*angular"

# Liberar puertos
fuser -k 8000/tcp 2>/dev/null
fuser -k 4200/tcp 2>/dev/null

echo "✅ Todos los servidores detenidos"
echo "   Puerto 8000: libre"
echo "   Puerto 4200: libre"
