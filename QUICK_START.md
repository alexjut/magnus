# 🚀 Magnus ERP - Quick Start Guide

**Estado:** ✅ TODOS LOS SERVICIOS OPERACIONALES

---

## 📱 Acceso Inmediato

### Frontend (Aplicación Web)
```
URL: http://localhost:4200
Usuario: alexjut@magnus.com
Contraseña: alexjut1030
```

### Backend (API Documentation)
```
API Root: http://localhost:8000/api/v1/
Swagger UI: http://localhost:8000/api/schema/swagger-ui/
ReDoc: http://localhost:8000/api/schema/redoc/
Django Admin: http://localhost:8000/admin/
```

---

## ⚡ Requisitos para Usar

1. **Asegurate que Angular esté corriendo:**
   ```bash
   # En terminal del proyecto
   cd frontend
   npm run start
   # Debe mostrar: "Application bundle generation complete"
   ```

2. **Asegurate que Django esté corriendo:**
   ```bash
   # En otra terminal
   python3 manage.py runserver 0.0.0.0:8000
   # Debe mostrar: "Starting development server at http://0.0.0.0:8000/"
   ```

3. **Abre en navegador:**
   - http://localhost:4200

---

## 🔑 Credenciales Oficiales

### Usuario Principal
- **Email:** `alexjut@magnus.com`
- **Contraseña:** `alexjut1030`
- **Rol:** Superusuario

### Usuario Secundario
- **Email:** `leo@magnus.com`
- **Contraseña:** `leo123`
- **Rol:** Superusuario

---

## 📊 Módulos Disponibles

### Inventory (Inventario)
- Dashboard de stock
- Listado de productos
- Gestión de ubicaciones
- Ledger de movimientos
- Configuración SKU

### Quotations (Cotizaciones)
- Crear cotizaciones
- Generar PDF
- Gestionar estados
- Cálculo automático IVA 19%

### Sales (Ventas)
- Gestión de clientes
- (Órdenes de venta - en desarrollo)

### Accounting (Contabilidad)
- Plan de cuentas
- Asientos contables
- Períodos contables

### Home (Dashboard)
- KPIs principales
- Gráficos de resumen

---

## 🛠️ Arquitectura

```
┌─────────────────────┐
│  Browser (4200)     │  ← Angular App
├─────────────────────┤
│  Backend (8000)     │  ← Django REST API
├─────────────────────┤
│  SQLite (local)     │  ← Database
└─────────────────────┘
```

### Puertos
- **4200:** Frontend (Angular)
- **8000:** Backend (Django)
- **5432:** PostgreSQL (solo en Docker)
- **6379:** Redis (solo en Docker)

---

## 🔒 Seguridad

- **Autenticación:** JWT tokens
- **CORS:** Habilitado para localhost:4200
- **Interceptor:** JWT automático en todas las requests
- **Token TTL:** 60 min (access), 7 días (refresh)

---

## 📈 Flujo Típico

1. Abre http://localhost:4200
2. Inicia sesión con alexjut@magnus.com / alexjut1030
3. Se redirige automáticamente a /home (dashboard)
4. Navega usando el menú lateral
5. Los datos vienen del backend en tiempo real

---

## ⚠️ Si no funciona

### Problema: "Conexión rechazada" en puerto 4200
**Solución:**
```bash
# Verifica que Angular está corriendo
ps aux | grep "ng serve"

# Si no, reinicia:
cd /home/alexjut/proyectos/antigravity/frontend
npm run start
```

### Problema: "CORS error" en console
**Solución:** Django debe estar corriendo:
```bash
python3 manage.py runserver 0.0.0.0:8000
```

### Problema: "Login fallido"
**Solución:**
1. Abre http://localhost:8000/admin/
2. Verifica que el usuario existe
3. Si no existe, crea uno:
   ```bash
   python manage.py setup_users
   ```

### Problema: Cache del navegador
**Solución:**
1. Abre en modo incógnito (Ctrl+Shift+N)
2. O limpia cache (F12 → Application → Clear Storage)

---

## 📚 Documentación Completa

Ver [DIAGNOSTIC_AND_STATUS.md](DIAGNOSTIC_AND_STATUS.md) para:
- Análisis arquitectónico completo
- Pruebas de QA detalladas
- Stack tecnológico
- Endpoints disponibles
- Troubleshooting avanzado

---

## 🎯 Próximos Pasos

1. ✅ Frontend accesible
2. ✅ Backend operacional
3. ✅ Autenticación funcionando
4. ⏭️ Crear primer registro en Inventory
5. ⏭️ Crear primera Cotización
6. ⏭️ Agregar usuarios adicionales

---

**Última actualización:** 7 de Enero de 2026  
**Estado:** Sistema 100% Operacional ✅

