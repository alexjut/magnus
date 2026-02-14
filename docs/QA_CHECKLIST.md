# 🧪 QA Checklist - Magnus ERP

## Estado de Servicios ✅

- ✅ Backend Django: `http://localhost:8000` (Running ~20h)
- ✅ Frontend Angular: `http://localhost:4200` (Running ~18h)

---

## FASE 1: Login y Autenticación

### Backend Admin
- [ ] Ir a: `http://localhost:8000/admin/`
- [ ] Login con:
  - Username: `alexjut`
  - Password: `alexjut1030`
- [ ] ✅ Verificar que carga el dashboard Jazzmin
- [ ] ✅ Verificar que aparecen los módulos en sidebar:
  - Company
  - **Accounting** 🆕
  - Quotations
  - Sales
  - Inventory
  - Auth

### Frontend Angular
- [ ] Ir a: `http://localhost:4200`
- [ ] Si hay login, usar:
  - Email: `alexjut@magnus.com`
  - Password: `alexjut1030`
- [ ] ✅ Verificar que carga dashboard
- [ ] ✅ Verificar navegación en menu

---

## FASE 2: Módulo de Contabilidad (NUEVO)

### Admin - Plan de Cuentas
- [ ] Admin → Accounting → Chart of accounts
- [ ] ✅ Debe mostrar **40 cuentas**
- [ ] Verificar que aparecen:
  - 1105 - Caja
  - 1110 - Bancos
  - 1305 - Cuentas por Cobrar Clientes
  - 4135 - Ventas - Camisetas y Textiles
  - 6135 - Costo de Ventas - Producción Propia
- [ ] Click en una cuenta → Editar
- [ ] ✅ Verificar campos:
  - Código
  - Nombre
  - Tipo de Cuenta
  - Naturaleza
  - Costo Fijo / Costo Variable

### Admin - Centros de Costo
- [ ] Admin → Accounting → Cost centers
- [ ] ✅ Debe mostrar **5 centros**:
  - CC-PROD - Producción Propia
  - CC-TERC - Tercerización
  - CC-PROM - Promocionales
  - CC-PERSO - Personalización
  - CC-ADMIN - Administrativo
- [ ] Click en uno → Editar
- [ ] ✅ Verificar campos funcionan

### Admin - Políticas Contables
- [ ] Admin → Accounting → Accounting policies
- [ ] ✅ Debe mostrar **4 políticas**:
  - inventory_method: PROMEDIO
  - revenue_recognition: FACTURA
  - depreciation_method: LINEAL
  - currency: COP
- [ ] ✅ Verificar campo "Actualizado Por" muestra usuario

### Admin - Asientos Contables
- [ ] Admin → Accounting → Journal entries
- [ ] Click "Add Journal Entry"
- [ ] Llenar:
  - Fecha: Hoy
  - Referencia: `TEST-001`
  - Descripción: `Asiento de prueba`
  - Estado: Borrador
- [ ] En "Journal lines" (inline), agregar 2 líneas:
  - Línea 1: Cuenta 1105 (Caja), Débito: 100000
  - Línea 2: Cuenta 4135 (Ventas), Crédito: 100000
- [ ] Click "Save"
- [ ] ✅ Debe guardar sin errores
- [ ] ✅ Volver a la lista
- [ ] Seleccionar el asiento TEST-001
- [ ] Action → "Contabilizar asientos seleccionados"
- [ ] ✅ Debe cambiar a estado "POSTED"
- [ ] ✅ Intentar editar → Debe estar bloqueado

### Admin - Terceros
- [ ] Admin → Accounting → Third parties
- [ ] Click "Add Third Party"
- [ ] Llenar:
  - NIT: 900123456-7
  - Nombre: Proveedor Test
  - Tipo: Proveedor
- [ ] Save
- [ ] ✅ Debe crear correctamente

### Admin - Presupuestos
- [ ] Admin → Accounting → Budgets
- [ ] Click "Add Budget"
- [ ] Llenar:
  - Año: 2026
  - Mes: 1
  - Cuenta: 4135 (Ventas Camisetas)
  - Monto: 5000000
  - Versión: 1
  - Activo: ✓
- [ ] Save
- [ ] ✅ Debe crear sin errores

---

## FASE 3: Módulo de Cotizaciones

### Backend Admin
- [ ] Admin → Quotations → Quotations
- [ ] ✅ Verificar que aparecen cotizaciones existentes
- [ ] Click en una cotización
- [ ] ✅ Verificar datos:
  - Cliente
  - Items
  - Subtotal
  - IVA
  - Total
  - Estado

### Frontend Angular
- [ ] Ir a: `http://localhost:4200/quotations`
- [ ] ✅ Debe mostrar lista de cotizaciones
- [ ] ✅ Verificar columnas:
  - Referencia
  - Cliente
  - Fecha
  - Total
  - Estado
  - Acciones

### Descargar PDF
- [ ] En lista de cotizaciones, click botón "Download PDF"
- [ ] ✅ Debe descargar archivo PDF
- [ ] Abrir PDF
- [ ] ✅ Verificar que contiene:
  - **Logo Magnus** 🆕 (arriba izquierda)
  - Información empresa (NIT, teléfonos, email)
  - Datos cliente
  - Items con precios
  - Subtotal, IVA, Total
  - Términos de pago

### Enviar por Email
- [ ] Click botón "Send Email" en una cotización
- [ ] ✅ Debe mostrar confirmación
- [ ] ✅ Verificar en consola del servidor que se intentó enviar
- [ ] **Nota:** Email real solo funciona si configuraste `EMAIL_HOST_PASSWORD` en `.env.local`

### Ver Detalle
- [ ] Click en una cotización
- [ ] ✅ Debe abrir página de detalle
- [ ] ✅ Verificar que muestra toda la información

---

## FASE 4: Módulo de Compañía

### Configuración de Empresa
- [ ] Admin → Company → Company settings
- [ ] ✅ Debe haber 1 registro
- [ ] Click para editar
- [ ] ✅ Verificar campos actuales:
  - Name: Magnus ERP
  - NIT: 901706753-7
  - Phone 1: 312 307 3700
  - Phone 2: 310 863 9670
  - Email: magnusinova800@gmail.com
  - Banco: BANCO COLPATRIA
  - Cuenta: 4532016690
- [ ] Modificar algún campo
- [ ] Save
- [ ] ✅ Debe guardar cambios

---

## FASE 5: Inventario

### Admin
- [ ] Admin → Inventory → Products
- [ ] ✅ Verificar que hay productos
- [ ] Admin → Inventory → Locations
- [ ] ✅ Verificar ubicaciones
- [ ] Admin → Inventory → Stock movements
- [ ] ✅ Ver movimientos de stock

---

## FASE 6: Integraciones Automáticas (Opcional)

### Activar Contabilización Automática

**⚠️ Solo hacer esto si quieres probar la integración automática**

1. Editar archivo `.env.local`:
```bash
ACCOUNTING_AUTO_JOURNAL=True
```

2. Reiniciar servidor Django:
```bash
# Ctrl+C en la terminal del servidor
python3 manage.py runserver 0.0.0.0:8000
```

3. Crear un movimiento de inventario:
   - Admin → Inventory → Stock movements → Add
   - Llenar datos
   - Save

4. Verificar asiento automático:
   - Admin → Accounting → Journal entries
   - ✅ Debe aparecer nuevo asiento con:
     - Source module: "inventory"
     - Estado: Draft
     - Líneas automáticas

---

## FASE 7: Verificación de Errores

### Console del Navegador
- [ ] Abrir DevTools (F12)
- [ ] Tab "Console"
- [ ] ✅ NO debe haber errores rojos
- [ ] ✅ Warnings en amarillo son aceptables

### Terminal del Backend
- [ ] Revisar terminal donde corre Django
- [ ] ✅ NO debe haber errores 500
- [ ] ✅ Requests 200 OK son correctos

### Terminal del Frontend
- [ ] Revisar terminal de Angular
- [ ] ✅ NO debe haber errores de compilación
- [ ] ✅ Warnings son aceptables

---

## FASE 8: Pruebas de Regresión

### Funcionalidad Existente NO debe romperse
- [ ] ✅ Login funciona
- [ ] ✅ Dashboard carga
- [ ] ✅ Quotations módulo funciona
- [ ] ✅ PDF se descarga
- [ ] ✅ Inventory admin funciona
- [ ] ✅ Sales admin funciona

---

## Criterios de Éxito ✅

### Obligatorios
- [ ] Admin de contabilidad accesible
- [ ] 40 cuentas contables visibles
- [ ] 5 centros de costo visibles
- [ ] Se puede crear asiento manualmente
- [ ] Se puede contabilizar asiento
- [ ] Logo Magnus aparece en PDFs de cotización
- [ ] Configuración de empresa editable
- [ ] NO hay errores en consola
- [ ] Funcionalidad existente NO se rompió

### Opcionales
- [ ] Asientos automáticos funcionan (si activado)
- [ ] Email de cotización se envía (si configurado)

---

## Problemas Comunes y Soluciones

### Error: "No module named 'accounting'"
**Solución:** Reiniciar servidor Django

### Error: Logo no aparece en PDF
**Verificar:** 
```bash
ls -la /home/alexjut/proyectos/antigravity/static/images/magnus-logo.png
```
Debe existir el archivo.

### Error: No se pueden crear asientos
**Verificar:** 
- Plan de cuentas cargado (`python manage.py seed_accounting`)
- Usuario tiene permisos

### Frontend no carga
**Verificar:**
```bash
cd frontend && npm run start
```

---

## Reporte de Bugs

Si encuentras algún problema:

1. ✅ Anota el error exacto
2. ✅ Toma screenshot
3. ✅ Copia el stack trace de consola
4. ✅ Indica en qué paso ocurrió

---

**Última actualización:** 2026-01-06
**Módulos a probar:** Accounting (nuevo), Quotations, Company, Inventory
