# 🎨 Configuración de Jazzmin - Django Admin Moderno

## ¿Qué es Jazzmin?

Jazzmin es una librería que moderniza el Django Admin con:
- Tema Bootstrap 4 responsive
- Iconos Font Awesome
- Sidebar customizable
- Colores y branding personalizables
- Dashboard mejorado

## Ubicación en el Proyecto

**Archivo:** `config/settings.py`

**IMPORTANTE:** Jazzmin DEBE ir ANTES de `django.contrib.admin` en `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    "jazzmin",  # ← PRIMERO
    "django.contrib.admin",
    # ... resto de apps
]
```

---

## Configuración Actual - Magnus ERP

### 🏢 Branding

```python
"site_title": "Magnus ERP Admin"      # Título en browser tab
"site_header": "Magnus ERP"           # Encabezado principal
"site_brand": "Magnus"                # Nombre corto en sidebar
"welcome_sign": "Bienvenido..."       # Mensaje de bienvenida
"copyright": "Magnus Innovation SAS"  # Footer
```

### 🔍 Búsqueda Global

Busca en estos modelos desde el header:
- Users
- Customers  
- Products

### 🔗 Top Menu Links

Menú superior con accesos rápidos:
- Inicio → Admin index
- API Docs → Swagger UI
- Frontend → Angular app
- Users → Gestión de usuarios
- Quotations → App de cotizaciones

### 👤 User Menu

Menú del usuario (esquina superior derecha):
- Configuración de Empresa
- Perfil de usuario

### 🎨 Iconos

Cada modelo tiene su icono Font Awesome:

| Módulo | Icono |
|--------|-------|
| Company Settings | `fa-building` |
| Quotations | `fa-file-invoice-dollar` |
| Products | `fa-box` |
| Customers | `fa-user-tie` |
| Locations | `fa-warehouse` |

**Ver todos los iconos:** [Font Awesome Gallery](https://fontawesome.com/icons)

### 📊 Orden de Apps en Sidebar

```python
"order_with_respect_to": [
    "company",      # Configuración primero
    "quotations",   # Cotizaciones
    "sales",        # Ventas  
    "inventory",    # Inventario
    "auth",         # Usuarios al final
]
```

### 🎛️ UI Tweaks

**Tema:** Default (claro)
**Navbar:** Dark  
**Sidebar:** Dark Primary (azul oscuro)
**Layout:** Sidebar fijo, navbar fijo

---

## Cómo Personalizar

### Cambiar Colores

Edita `JAZZMIN_UI_TWEAKS` en `settings.py`:

```python
"navbar": "navbar-dark"           # navbar-light, navbar-dark
"sidebar": "sidebar-dark-primary" # Primario azul oscuro
"accent": "accent-primary"        # Color de acentos
"theme": "default"                # default, cerulean, cosmo, etc.
```

### Agregar Logo

1. Coloca logo en `/static/images/magnus-logo.png`
2. Actualiza settings:
   ```python
   "site_logo": "images/magnus-logo.png"
   "login_logo": "images/magnus-logo.png"
   ```

### Agregar Icono a Nuevo Modelo

```python
"icons": {
    "mi_app.MiModelo": "fas fa-rocket"
}
```

### Agregar Link Custom en Sidebar

```python
"custom_links": {
    "mi_app": [{
        "name": "Reportes",
        "url": "/reportes/",
        "icon": "fas fa-chart-bar",
        "permissions": ["mi_app.view_reporte"]
    }]
}
```

---

## Documentación Oficial

- **Docs:** https://django-jazzmin.readthedocs.io/
- **GitHub:** https://github.com/farridav/django-jazzmin
- **Demo:** https://django-jazzmin.herokuapp.com/

---

## Checklist de Mejoras Aplicadas ✅

- [x] Branding Magnus ERP
- [x] Iconos Font Awesome para todos los modelos
- [x] Búsqueda global (Users, Customers, Products)
- [x] Top menu con links útiles (API, Frontend)
- [x] User menu con Configuración de Empresa
- [x] Orden lógico de apps (Company first)
- [x] Tema oscuro en sidebar
- [x] Related modal activo
- [x] Horizontal tabs en changeforms

---

## Para Siempre Tener en Cuenta

1. **Jazzmin va PRIMERO** en INSTALLED_APPS
2. **Reiniciar servidor** después de cambios en JAZZMIN_SETTINGS
3. **Usar iconos consistentes** (todos de Font Awesome)
4. **Documentar nuevos models** agregando iconos
5. **Mantener orden lógico** en sidebar

---

**Última actualización:** 2026-01-05  
**Configurado por:** Antigravity AI
