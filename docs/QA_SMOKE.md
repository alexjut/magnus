# 🔍 Guía de Smoke Testing - Magnus ERP

Esta guía proporciona pasos rápidos para verificar que el sistema funcione correctamente después de cargar datos de demostración.

---

## 📋 Pre-requisitos

- Backend Django corriendo en `http://localhost:8000`
- Frontend Angular corriendo en `http://localhost:4200`
Usuarios configurados (`alexjut@magnus.com` o `leo@magnus.com`)

---

## 🌱 Paso 1: Cargar Datos de Demostración

```bash
# Desde la raíz del proyecto
python3 manage.py seed_demo_data
```

**Resultado esperado:**
```
✅ Seed completado - Negocio de confección personalizada
   📊 9 productos creados
   🧵 6 materias primas
   📍 2 ubicaciones (Almacén + Taller)
   💼 Tipos: Estándar, Personalizable, Pedido Especial

🎯 Dashboard listo con datos REALES del negocio!
```

---

## 🎯 Paso 2: Verificar Dashboard (Frontend)

### 2.1 Abrir Dashboard
1. Ir a `http://localhost:4200`
2. Login con `alexjut@magnus.com` / `alexjut1030`
3. Deberías ver el dashboard principal

### 2.2 Verificar KPIs
En el dashboard debes ver:

**Inventario Total:**
- ✅ **Valor en Costo:** > COP $0 (debería mostrar valor total del inventario al costo)
- ✅ **Valor de Venta:** > COP $0 (debería mostrar valor total al precio de venta)
- ✅ **Margen Potencial:** Porcentaje de ganancia (debería ser > 0%)

**Productos Activos:**
- ✅ **Total Productos:** ~9 productos activos
- ✅ **Materias Primas:** ~6 materias primas
- ✅ **Ubicaciones:** 2 ubicaciones

**Movimientos Recientes:**
- ✅ Al menos 3-5 movimientos visibles
- ✅ Tipos: Compras, Ventas, Ajustes
- ✅ Cantidades positivas (entradas) y negativas (salidas)

---

## 📦 Paso 3: Verificar Catálogo de Productos

### 3.1 Navegar a Productos
1. Ir a sección "Inventario" → "Productos"
2. Deberías ver listado de productos

### 3.2 Productos Esperados
Verifica que existan estos productos:

| SKU | Nombre | Tipo | Precio Venta |
|-----|--------|------|--------------|
| CAM-FRA-001 | Camiseta Franela Básica | Estándar | $25,000 |
| CAM-PERS-001 | Camiseta Personalizable | Personalizable | $35,000 |
| CAM-FUT-001 | Camiseta de Fútbol | Pedido Especial | $65,000 |
| HOO-GAP-001 | Hoodie Estilo GAP | Estándar | $85,000 |
| TAZ-PERS-001 | Taza Personalizada | Personalizable | $18,000 |
| BAND-PERS-001 | Bandera Personalizada | Personalizable | $35,000 |

### 3.3 Filtros y Búsqueda
- ✅ Filtrar por categoría: "Camisetas", "Hoodies", "Merchandising"
- ✅ Filtrar por color: Negro, Blanco, Azul, Rojo
- ✅ Filtrar por talla: XS, S, M, L, XL, UNI
- ✅ Buscar por SKU o nombre

---

## 🧵 Paso 4: Verificar Materias Primas

### 4.1 Navegar a Materias Primas
1. Ir a "Inventario" → "Materias Primas"

### 4.2 Materias Esperadas
Verifica que existan:

| SKU | Nombre | Costo Unitario |
|-----|--------|----------------|
| TEL-ALG-B | Tela de Algodón Blanca | $25,000/m² |
| TEL-FRA-N | Tela Franela Negra | $20,000/m² |
| TINT-NEG | Tinta Textil Negra | $35,000/L |
| CIE-MET-L | Cierre Metálico Grande | $3,000/und |
| HIL-POL-B | Hilo Poliéster Blanco | $8,000/cono |

---

## 📊 Paso 5: Verificar MovimientosStock

### 5.1 Navegar a Movimientos
1. Ir a "Inventario" → "Movimientos de Stock"

### 5.2 Verificaciones
- ✅ Ver movimientos de entrada (compras, ajustes)
- ✅ Ver movimientos de salida (ventas)
- ✅ Filtrar por tipo: PURCHASE, SALE, ADJUSTMENT
- ✅ Filtrar por ubicación: Almacén Principal, Taller de Producción
- ✅ Ver detalles: cantidad, referencia, descripción

---

## ✏️ Paso 6: Crear Nuevo Producto (CRUD)

### 6.1 Crear Producto
1. Ir a "Productos" → Botón "Nuevo Producto"
2. Llenar formulario:
   - **SKU:** `TEST-001`
   - **Nombre:** `Producto de Prueba`
   - **Categoría:** Seleccionar "Camisetas"
   - **Costo:** `10000`
   - **Precio Venta:** `25000`
   - **Tipo:** Estándar
3. Guardar
4. ✅ Producto debe aparecer en el listado

### 6.2 Editar Producto
1. Abrir el producto recién creado
2. Cambiar precio de venta a `30000`
3. Guardar
4. ✅ Cambio debe reflejarse

### 6.3 Eliminar/Desactivar (Opcional)
1. Desactivar producto de prueba
2. ✅ No debe aparecer en productos activos

---

## 🧪 Paso 7: Ejecutar Tests Automatizados

### 7.1 Tests de Backend
```bash
# Ejecutar todos los tests de inventario
python3 manage.py test inventory.tests -v 2

# O con pytest (si está instalado)
pytest inventory/tests.py -v
```

**Resultado esperado:**
```
✅ test_locations_endpoint_get ... ok
✅ test_categories_endpoint_get ... ok
✅ test_products_endpoint_get ... ok
✅ test_create_product_post ... ok
✅ test_dashboard_summary_endpoint ... ok
✅ test_dashboard_insights_endpoint ... ok
✅ test_full_product_workflow ... ok

Ran X tests in X.XXXs
OK
```

### 7.2 Verificar Coverage (Opcional)
```bash
# Si tienes coverage instalado
coverage run --source='.' manage.py test inventory
coverage report
```

---

## ✅ Checklist de Verificación Final

### Backend API
- [ ] `/api/v1/inventory/locations/` responde con 200
- [ ] `/api/v1/inventory/products/` responde con 200 y muestra productos
- [ ] `/api/v1/inventory/raw-materials/` responde con 200
- [ ] `/api/v1/inventory/categories/` responde con 200
- [ ] `/api/v1/inventory/colors/` responde con 200
- [ ] `/api/v1/inventory/sizes/` responde con 200
- [ ] `/api/v1/inventory/stock/` responde con 200 y muestra movimientos
- [ ] `/api/v1/inventory/dashboard/summary/` retorna KPIs válidos

### Frontend UI
- [ ] Dashboard carga correctamente
- [ ] KPIs muestran valores > 0
- [ ] Listado de productos carga
- [ ] Categorías, colores y tallas se cargan en filtros
- [ ] Movimientos recientes aparecen en dashboard
- [ ] Puede crear nuevo producto
- [ ] Puede editar producto existente
- [ ] Búsqueda funciona correctamente

### Datos
- [ ] ~9 productos creados
- [ ] ~6 materias primas creadas
- [ ] 2 ubicaciones (Almacén + Taller)
- [ ] Movimientos de stock existen
- [ ] Valor de inventario > $0

---

## 🐛 Solución de Problemas

### Dashboard no muestra datos
1. Verificar que el seed se ejecutó: `python3 manage.py seed_demo_data`
2. Verificar que el backend responde: `curl http://localhost:8000/api/v1/inventory/dashboard/summary/`
3. Revisar logs del backend

### Productos no aparecen
1. Verificar filtros activos en el frontend
2. Verificar que `is_active=True` en los productos
3. Ejecutar seed nuevamente

### Tests fallan
1. Verificar que el usuario de prueba existe
2. Limpiar base de datos y reejecutar migrations
3. Revisar logs de errores específicos

---

## 📝 Comandos Rápidos de Referencia

```bash
# Limpiar y recargar datos
python3 manage.py flush --no-input
python3 manage.py migrate
python3 manage.py setup_users
python3 manage.py seed_demo_data

# Ejecutar tests
python3 manage.py test inventory.tests -v 2

# Verificar endpoints (desde terminal)
curl http://localhost:8000/api/v1/health/
curl http://localhost:8000/api/v1/inventory/products/ | jq
curl http://localhost:8000/api/v1/inventory/dashboard/summary/ | jq

# Iniciar servicios
python3 manage.py runserver 0.0.0.0:8000
cd frontend && npm run start
```

---

## 🎉 Resultado Exitoso

Si todos los pasos anteriores pasan, tu sistema Magnus ERP está funcionando correctamente con:

✅ Datos de demostración realistas cargados  
✅ Dashboard mostrando KPIs precisos  
✅ CRUD de productos funcionando  
✅ Movimientos de stock registrados  
✅ Tests automatizados pasando  

**¡El sistema está listo para usar o demostrar!** 🚀
