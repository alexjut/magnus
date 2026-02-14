#!/bin/bash
# Script para iniciar ambos servidores de Magnus ERP
# Este script debe ejecutarse desde WSL

echo "======================================"
echo "Iniciando Magnus ERP..."
echo "======================================"
echo ""

# Ir al directorio del proyecto
cd /home/alexjut/proyectos/antigravity || exit 1

# Verificar que estamos en el directorio correcto
if [ ! -f "manage.py" ]; then
    echo "❌ Error: No se encuentra manage.py"
    echo "Directorio actual: $(pwd)"
    exit 1
fi

echo "✅ Directorio del proyecto encontrado"
echo ""

# Iniciar backend en background
echo "🚀 Iniciando backend Django..."
python3 manage.py runserver 0.0.0.0:8000 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"

# Esperar a que el backend inicie
sleep 5

# Verificar que el backend está corriendo
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "❌ El backend falló al iniciar"
    exit 1
fi

echo "✅ Backend iniciado correctamente"
echo ""

# Iniciar frontend
echo "🚀 Iniciando frontend Angular..."
cd frontend || exit 1

npm run start &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

cd ..

# Esperar a que el frontend compile
echo "   Esperando compilación de Angular..."
sleep 15

# Verificar que el frontend está corriendo
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "❌ El frontend falló al iniciar"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo "✅ Frontend iniciado correctamente"
echo ""
echo "======================================"
echo "✅ Magnus ERP está corriendo!"
echo "======================================"
echo ""
echo "Frontend: http://localhost:4200"
echo "Backend:  http://localhost:8000"
echo ""
echo "Credenciales:"
echo "  Email:    alexjut@magnus.com"
echo "  Password: alexjut1030"
echo ""
echo "Presiona Ctrl+C para detener los servidores"
echo ""

# Función para limpiar al salir
cleanup() {
    echo ""
    echo "Deteniendo servidores..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ Servidores detenidos"
    exit 0
}

trap cleanup SIGINT SIGTERM

# Mantener el script corriendo
wait
