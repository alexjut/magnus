# Guía de QA - Sistema de Cotizaciones Magnus ERP

## Objetivo

Verificar que el sistema de cotizaciones funciona correctamente end-to-end, desde la creación hasta la descarga del PDF.

---

## Pre-requisitos

- [ ] Backend corriendo: `python3 manage.py runserver`
- [ ] Frontend corriendo: `cd frontend && npm run start`
- [ ] Base de datos con datos de prueba: `python3 manage.py seed_demo_data`
- [ ] Al menos 1 cliente registrado
- [ ] Al menos 2 productos con precios

---

## Test 1: Listar Cotizaciones

**Objetivo:** Verificar que se pueden listar cotizaciones existentes.

### Pasos:
1. Navegar a `/quotations`
2. Verificar que se muestra la tabla de cotizaciones
3. Verificar columnas: Referencia, Cliente, Fecha, Total, Estado, Acciones

### Resultado Esperado:
✅ Tabla vacía o con cotizaciones existentes  
✅ Sin errores en consola

---

## Test 2: Crear Cotización con Productos

**Objetivo:** Crear nueva cotización seleccionando productos del inventario.

### Pasos:
1. Click en "+ Nueva Cotización"
2. Llenar datos del cliente:
   - Nombre: "Cliente Test QA"
   - Cédula: "123456789"
   - Teléfono: "300 123 4567"
   - Email: "test@test.com"
   - Ciudad: "Bogotá"
3. Agregar producto 1:
   - Seleccionar "Camiseta Estampada"
   - Cantidad: 60
   - Click "Agregar"
4. Agregar producto 2:
   - Seleccionar "Hoodie GAP"
   - Cantidad: 20
   - Click "Agregar"
5. Verificar cálculos automáticos:
   - Subtotal = (60 × $37,000) + (20 × $85,000) = $3,920,000
   - IVA 19% = $744,800
   - Total = $4,664,800
6. Click "Crear Cotización"

### Resultado Esperado:
✅ Cotización creada exitosamente  
✅ Redirige a listado  
✅ Nueva cotización visible con referencia COT-2026-XXXX  
✅ Estado = "Borrador"  
✅ Total correcto: $4,664,800

---

## Test 3: Verificar Cálculo de IVA

**Objetivo:** Confirmar que IVA se calcula correctamente (19% DIAN Colombia).

### Pasos:
1. Crear cotización con 1 producto:
   - Camiseta × 100 unidades
   - Precio unitario: $25,000
2. Verificar cálculos en vista previa:
   - Subtotal = $2,500,000
   - IVA 19% = $475,000
   - Total = $2,975,000

### Resultado Esperado:
✅ IVA = Subtotal × 0.19  
✅ Total = Subtotal + IVA  
✅ Sin errores de redondeo

---

## Test 4: Verificar Lógica de Pago según Stock

**Objetivo:** Confirmar que términos de pago se ajustan si no hay stock.

### Pasos:
1. Crear cotización con cantidad grande (>100 unidades)
2. Backend debe detectar posible falta de stock
3. Verificar campo "Forma de Pago" en PDF debe decir:
   - "50% anticipo para compra de materiales, 50% contra entrega"

### Resultado Esperado:
✅ Si cantidad > 100: términos incluyen "compra de materiales"  
✅ Si cantidad ≤ 100: términos estándar

---

## Test 5: Enviar Cotización (FSM Transition)

**Objetivo:** Cambiar estado de DRAFT → SENT.

### Pasos:
1. En listado de cotizaciones, ubicar una en estado "Borrador"
2. Click icono 📧 "Enviar"
3. Confirmar acción
4. Refrescar página

### Resultado Esperado:
✅ Estado cambia a "Enviada"  
✅ Badge azul  
✅ Campo `sent_at` poblado en backend

---

## Test 6: Aceptar Cotización

**Objetivo:** Cambiar estado de SENT → ACCEPTED.

### Pasos:
1. Asegurarse de tener cotización en estado "Enviada"
2. Click icono ✅ "Aceptar"
3. Confirmar acción
4. Refrescar

### Resultado Esperado:
✅ Estado cambia a "Aceptada"  
✅ Badge verde  
✅ `accepted_at` poblado

---

## Test 7: Rechazar Cotización

**Objetivo:** Cambiar estado de SENT → REJECTED.

### Pasos:
1. Cotización en estado "Enviada"
2. Click icono ❌ "Rechazar"
3. Confirmar

### Resultado Esperado:
✅ Estado cambia a "Rechazada"  
✅ Badge rojo  
✅ `rejected_at` poblado

---

## Test 8: Descargar PDF

**Objetivo:** Generar y descargar PDF profesional.

### Pasos:
1. Seleccionar cualquier cotización
2. Click icono 📄 "Descargar PDF"
3. Esperar descarga
4. Abrir PDF

### Resultado Esperado:
✅ PDF descarga automáticamente  
✅ Nombre: `cotizacion-COT-2026-XXXX.pdf`  
✅ Contenido del PDF:
   - Logo/datos de Magnus (NIT, contactos)
   - Referencia de cotización
   - Fecha y válida hasta
   - Datos del cliente completos
   - Tabla de productos con cantidades y precios
   - **Subtotal claramente separado**
   - **IVA 19% explícito**
   - **Total final**
   - Términos de pago
   - Tiempo de entrega
   - Cuentas bancarias

---

## Test 9: Validar FSM (Estados Inválidos)

**Objetivo:** Verificar que transiciones inválidas son bloqueadas.

### Pasos:
1. Intentar aceptar cotización en estado "Borrador" (debe fallar)
2. Intentar enviar cotización ya "Aceptada" (debe fallar)

### Resultado Esperado:
✅ Backend retorna error 400  
✅ Mensaje: "Transición inválida"  
✅ Frontend muestra alert con error

---

## Test 10: Verificar Auto-generación de Referencia

**Objetivo:** Confirmar que referencias son únicas y secuenciales.

### Pasos:
1. Crear 3 cotizaciones seguidas
2. Verificar referencias:
   - COT-2026-0001
   - COT-2026-0002
   - COT-2026-0003

### Resultado Esperado:
✅ Formato: COT-YYYY-NNNN  
✅ Secuencial  
✅ Sin duplicados

---

## Test 11: Verificar Vigencia (15 días)

**Objetivo:** Confirmar que `valid_until` se setea automáticamente.

### Pasos:
1. Crear cotización en fecha 2026-01-05
2. Verificar campo "Válida hasta"
3. Debe ser: 2026-01-20 (+ 15 días)

### Resultado Esperado:
✅ `valid_until` = `quotation_date` + 15 días  
✅ Visible en listado y PDF

---

## Test 12: Test de Endpoints API (Backend)

**Objetivo:** Verificar endpoints directamente con curl.

### GET - Listar cotizaciones
```bash
curl http://localhost:8000/api/v1/quotations/
```

**Esperado:** Lista JSON de cotizaciones

### POST - Crear cotización
```bash
curl -X POST http://localhost:8000/api/v1/quotations/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "API Test",
    "customer_tax_id": "999",
    "items_data": [{
      "description": "Test Product",
      "quantity": 10,
      "unit_price": 5000,
      "unit": "Unidad"
    }]
  }'
```

**Esperado:** Cotización creada, status 201

### GET - PDF
```bash
curl http://localhost:8000/api/v1/quotations/{id}/pdf/ --output test.pdf
```

**Esperado:** Archivo `test.pdf` descargado

---

## Test 13: Test Automatizados (Backend)

**Objetivo:** Ejecutar suite de tests de Django.

### Comando:
```bash
python3 manage.py test quotations --verbosity=2
```

### Resultado Esperado:
✅ 12 tests ejecutados  
✅ 0 fallos  
✅ 0 errores  
✅ Cobertura > 80%

---

## Checklist Final

### Funcionalidad Core
- [ ] Crear cotización con múltiples productos
- [ ] Cálculo automático IVA 19%
- [ ] Subtotal + IVA = Total correcto
- [ ] Generación de PDF profesional
- [ ] Descarga de PDF funciona

### Estados (FSM)
- [ ] DRAFT → SENT (enviar)
- [ ] SENT → ACCEPTED (aceptar)
- [ ] SENT → REJECTED (rechazar)
- [ ] Transiciones inválidas bloqueadas

### Validaciones
- [ ] Referencia auto-generada COT-YYYY-NNNN
- [ ] Vigencia auto +15 días
- [ ] Términos de pago ajustados según stock
- [ ] No se puede crear sin items

### PDF
- [ ] Logo y datos Magnus visibles
- [ ] Datos de cliente completos
- [ ] Tabla de productos correcta
- [ ] Subtotal, IVA y Total separados
- [ ] Términos comerciales completos

### UI/UX
- [ ] Badges de estado con colores correctos
- [ ] Iconos de acciones funcionan
- [ ] Redirecciones correctas
- [ ] Sin errores en consola browser

---

## Errores Comunes y Soluciones

### Error: "current_stock is not defined"
**Causa:** Product no tiene campo `current_stock` directo  
**Solución:** Se calcula con anotación en queryset

### Error: "Invalid FSM transition"
**Causa:** Intentando transición no permitida  
**Solución:** Verificar estado actual antes de acción

### PDF no descarga
**Causa:** Endpoint PDF no configurado  
**Solución:** Verificar URL `/api/v1/quotations/{id}/pdf/`

### IVA incorrecto
**Causa:** Error en cálculo  
**Solución:** Verificar fórmula: `subtotal * 0.19`

---

**¡Checklist completo indica sistema de cotizaciones listo para producción!** ✅
