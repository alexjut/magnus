#!/bin/bash
# Script para reiniciar servidores Django y Angular de forma limpia en WSL

echo "🔄 Limpiando procesos anteriores..."

# Matar Python/Django
pkill -9 -f "python.*manage.py runserver" 2>/dev/null
pkill -9 -f "python3.*manage.py runserver" 2>/dev/null

# Matar Node/Angular
pkill -9 -f "ng serve" 2>/dev/null
pkill -9 -f "node.*angular" 2>/dev/null

# Liberar puertos
fuser -k 8000/tcp 2>/dev/null
fuser -k 4200/tcp 2>/dev/null

echo "✅ Procesos limpiados"
echo ""
sleep 2

echo "🚀 Iniciando Django en puerto 8000..."
cd /home/alexjut/proyectos/antigravity
python3 manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!
echo "   Django PID: $DJANGO_PID"

sleep 3

echo "🚀 Iniciando Angular en puerto 4200..."
cd /home/alexjut/proyectos/antigravity/frontend
npm run start &
ANGULAR_PID=$!
echo "   Angular PID: $ANGULAR_PID"

echo ""
echo "✅ Servidores iniciados:"
echo "   🐍 Django:  http://localhost:8000 (PID: $DJANGO_PID)"
echo "   🅰️  Angular: http://localhost:4200 (PID: $ANGULAR_PID)"
echo ""
echo "Para detener: pkill -9 -f 'runserver|ng serve'"
echo ""
echo "Esperando 5 segundos para verificar..."
sleep 5

# Verificar que estén corriendo
if ps -p $DJANGO_PID > /dev/null; then
   echo "✅ Django OK"
else
   echo "❌ Django falló"
fi

if ps -p $ANGULAR_PID > /dev/null; then
   echo "✅ Angular OK"
else
   echo "❌ Angular falló"
fi
