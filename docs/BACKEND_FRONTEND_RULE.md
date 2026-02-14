# 📋 REGLA CRÍTICA: Backend → Frontend

## Principio Fundamental

> **TODO módulo implementado en Backend Django DEBE tener su equivalente en Frontend Angular.**

---

## ¿Por qué es importante?

1. **Consistencia:** Los usuarios deben poder usar todas las funcionalidades desde la interfaz web
2. **Valor real:** Un módulo backend sin frontend NO aporta valor al usuario final
3. **ERP completo:** Magnus es un ERP web, no solo APIs

---

## Checklist Obligatorio por Módulo

Cuando crees un nuevo módulo backend, **SIEMPRE** hacer:

### Backend (Django)
- [ ] Modelos (`models.py`)
- [ ] Serializers (`serializers.py`)
- [ ] ViewSets (`views.py`)
- [ ] URLs (`urls.py`)
- [ ] Admin (`admin.py`)
- [ ] Migraciones

### Frontend (Angular)
- [ ] Regenerar cliente OpenAPI
- [ ] Crear módulo Angular (`ng generate module`)
- [ ] Crear componentes (list, detail, form)
- [ ] Crear servicios
- [ ] Añadir rutas (`app.routes.ts`)
- [ ] Añadir navegación (sidebar/menu)

---

## Módulos Actuales - Estado

### ✅ Completados (Backend + Frontend)

| Módulo | Backend | Frontend | Estado |
|--------|---------|----------|--------|
| **Quotations** | ✅ | ✅ | Completo |
| **Company** | ✅ | ⚠️ Parcial | Falta UI edición |

### ⚠️ Incompletos (Solo Backend)

| Módulo | Backend | Frontend | Acción Requerida |
|--------|---------|----------|------------------|
| **Accounting** | ✅ | ❌ | **FASE 4 ACTUAL** |
| **Inventory** | ✅ | ❌ | Pendiente |
| **Sales** | ✅ | ❌ | Pendiente |

---

## Flujo de Trabajo Correcto

### 1. Fase Backend
```bash
# Crear app
python manage.py startapp mi_modulo

# Implementar
- models.py
- serializers.py
- views.py (ViewSets)
- urls.py
- admin.py

# Migrar
python manage.py makemigrations
python manage.py migrate
```

### 2. Verificar APIs
```bash
# Swagger
http://localhost:8000/api/schema/swagger-ui/

# Verificar que aparecen los endpoints
```

### 3. Fase Frontend
```bash
cd frontend

# Regenerar cliente OpenAPI
npm run generate-api

# Crear módulo Angular
ng generate module features/mi-modulo
ng generate component features/mi-modulo/pages/mi-modulo-list
ng generate component features/mi-modulo/pages/mi-modulo-detail
ng generate component features/mi-modulo/pages/mi-modulo-form
```

### 4. Conectar
```typescript
// app.routes.ts
{
  path: 'mi-modulo',
  loadComponent: () => import('./features/mi-modulo/...')
}
```

### 5. Navegación
```typescript
// Agregar al menú principal
{
  label: 'Mi Módulo',
  icon: 'pi pi-icon',
  routerLink: '/mi-modulo'
}
```

---

## Ejemplo Completo: Accounting

### Backend ✅
```
accounting/
├── models.py          ✅ (8 modelos)
├── serializers.py     🔄 EN PROGRESO
├── views.py           🔄 EN PROGRESO  
├── urls.py            🔄 EN PROGRESO
├── admin.py           ✅
└── migrations/        ✅
```

### Frontend ❌ → 🔄
```
frontend/src/app/features/accounting/
├── pages/
│   ├── chart-of-accounts/
│   ├── journal-entries/
│   ├── budgets/
│   └── reports/
├── components/
└── services/
```

---

## Priorización

### Alta Prioridad (Usuario usa directo)
1. **Accounting** - Reportes financieros
2. **Quotations** - Cotizaciones (✅ Done)
3. **Inventory** - Gestión de stock
4. **Sales** - Clientes y ventas

### Media Prioridad (Admin usa más)
5. **Company** - Configuración empresa
6. **Auth** - Usuarios y permisos

---

## Anti-Patrones a Evitar

### ❌ MAL: Solo Backend
```
✅ Backend implemented
❌ No frontend
→ Usuario no puede usar la funcionalidad
```

### ❌ MAL: Admin como único frontend
```
✅ Django Admin funciona
❌ No hay UI moderna
→ Experiencia pobre para usuarios
```

### ✅ BIEN: Full Stack
```
✅ Backend APIs
✅ Angular UI moderna
✅ Navegación integrada
→ Usuario feliz 🎉
```

---

## Checklist Nueva Funcionalidad

Antes de considerar "terminada" una funcionalidad:

- [ ] ¿Modelo creado en Django?
- [ ] ¿API REST disponible?
- [ ] ¿Documentada en Swagger?
- [ ] ¿Componentes Angular creados?
- [ ] ¿Ruta agregada en `app.routes.ts`?
- [ ] ¿Link en navegación/menú?
- [ ] ¿Probado end-to-end?

**Si falta alguno → NO está terminado**

---

## Mantener Sincronizado

### Cuando agregas un modelo
1. Crear serializer
2. Crear viewset
3. Agregar URL
4. Regenerar OpenAPI
5. Crear componente Angular
6. **TODO EN LA MISMA SESIÓN**

### Cuando modificas un modelo
1. Migración Django
2. Actualizar serializer si necesario
3. Regenerar OpenAPI
4. Actualizar tipos TypeScript si necesario

---

## Herramientas de Verificación

### Backend
```bash
# Ver todas las URLs
python manage.py show_urls

# Verificar APIs
curl http://localhost:8000/api/v1/
```

### Frontend
```bash
# Verificar rutas Angular
grep -r "path:" frontend/src/app/app.routes.ts

# Verificar navegación
grep -r "routerLink" frontend/src/app/
```

---

## Documentación por Módulo

Cada módulo debe tener:

```markdown
# Módulo XYZ

## Backend
- Modelos: ...
- Endpoints: ...
- Permisos: ...

## Frontend
- Rutas: ...
- Componentes: ...
- Servicios: ...

## Integración
- OpenAPI client: ...
```

---

## Responsabilidades

### Developer (tú)
- Implementar backend completo
- Implementar frontend completo
- Regenerar cliente OpenAPI
- Documentar ambos lados

### No aceptable
- "Backend listo, frontend después"
- "Admin es suficiente"
- "APIs documentadas, ya está"

---

## Resumen

```
Backend Django → APIs REST → OpenAPI → Angular Components
     ✅              ✅          ✅           ✅

TODO DEBE ESTAR COMPLETO para considerar módulo "Done"
```

---

**Última actualización:** 2026-01-06  
**Aplica a:** Todos los módulos Magnus ERP  
**Prioridad:** 🔴 CRÍTICA
