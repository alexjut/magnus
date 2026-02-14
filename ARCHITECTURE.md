# Arquitectura Magnus ERP

## Visión General

Magnus ERP es una aplicación de gestión empresarial construida con:
- **Frontend:** Angular 19 con diseño premium y glassmorphism
- **Backend:** Django 5.0 REST API
- **Base de Datos:** PostgreSQL 16 (producción) / SQLite (desarrollo)
- **Cache:** Redis 7 (producción) / LocMem (desarrollo)
- **Admin DB:** pgAdmin 4

### 👤 Usuarios Oficiales del Sistema

> [!IMPORTANT]
> Estos usuarios SIEMPRE deben existir en el sistema.

- **Alex** (`alexjut@magnus.com` / `alexjut1030`) - Superusuario principal
- **Leo** (`leo@magnus.com` / `leo123`) - Superusuario secundario

Para configurarlos: `python manage.py setup_users`

---

## Diagrama de Arquitectura

```mermaid
graph TB
    subgraph "Usuario"
        USER[👤 Usuario]
    end
    
    subgraph "Frontend - 172.20.0.10"
        NGINX[Nginx<br/>Puerto 80]
        ANGULAR[Angular App<br/>Glassmorphism UI]
    end
    
    subgraph "Backend - 172.20.0.20"
        DJANGO[Django 5.0<br/>Puerto 8000]
        DRF[Django REST Framework]
        JWT[JWT Auth]
    end
    
    subgraph "Datos - 172.20.0.30"
        POSTGRES[(PostgreSQL 16<br/>Puerto 5432)]
    end
    
    subgraph "Cache - 172.20.0.40"
        REDIS[(Redis 7<br/>Puerto 6379)]
    end
    
    subgraph "Admin - 172.20.0.50"
        PGADMIN[pgAdmin 4<br/>Puerto 5051]
    end
    
    USER -->|HTTP| NGINX
    NGINX --> ANGULAR
    ANGULAR -->|API REST| DJANGO
    DJANGO --> DRF
    DRF --> JWT
    DJANGO -->|Read/Write| POSTGRES
    DJANGO -->|Cache| REDIS
    PGADMIN -->|Admin| POSTGRES
    
    style USER fill:#4A90E2,stroke:#2E5C8A,color:#fff
    style NGINX fill:#67C23A,stroke:#409F3C,color:#fff
    style DJANGO fill:#E6A23C,stroke:#B88230,color:#fff
    style POSTGRES fill:#409EFF,stroke:#2E73B8,color:#fff
    style REDIS fill:#F56C6C,stroke:#C94545,color:#fff
    style PGADMIN fill:#909399,stroke:#606266,color:#fff
```

---

## IPs y Puertos

### Producción (Docker)

| Servicio | IP Fija | Puerto Externo | Puerto Interno | URL |
|----------|---------|----------------|----------------|-----|
| **Frontend (Nginx)** | `172.20.0.10` | `80` | `80` | `http://localhost` |
| **Backend (Django)** | `172.20.0.20` | `8001` | `8000` | `http://localhost:8001` |
| **PostgreSQL** | `172.20.0.30` | `5432` | `5432` | `localhost:5432` |
| **Redis** | `172.20.0.40` | - | `6379` | `redis://172.20.0.40:6379` |
| **pgAdmin** | `172.20.0.50` | `5051` | `80` | `http://localhost:5051` |

### Desarrollo Local

| Servicio | IP | Puerto | URL |
|----------|-----|--------|-----|
| **Frontend (Angular)** | `127.0.0.1` | `4200` | `http://localhost:4200` |
| **Backend (Django)** | `127.0.0.1` | `8000` | `http://localhost:8000` |
| **Base de Datos** | - | - | SQLite (archivo local) |
| **Cache** | - | - | LocMem (memoria local) |

---

## Red Docker

- **Nombre:** `magnus_network`
- **Subnet:** `172.20.0.0/16`
- **Gateway:** `172.20.0.1`
- **Driver:** `bridge`

---

## Flujo de Datos

### 1. Autenticación
```
Usuario → Frontend → POST /api/v1/auth/login/ → Django
Django → Valida credenciales → PostgreSQL
Django ← Genera JWT tokens ← PostgreSQL
Usuario ← Retorna {access, refresh} ← Django
```

### 2. Operaciones CRUD
```
Usuario → Frontend → GET/POST/PUT/DELETE /api/v1/inventory/* → Django
Django → Valida JWT → Verifica permisos
Django → Consulta/Modifica → PostgreSQL
Django → Cachea resultado (opcional) → Redis
Usuario ← Retorna JSON ← Django
```

### 3. Dashboard
```
Usuario → Frontend → GET /api/v1/inventory/dashboard/ → Django
Django → Agrega datos → PostgreSQL
Django → Cachea métricas → Redis (TTL: 5 min)
Usuario ← Retorna KPIs JSON ← Django
```

---

## Módulos del Sistema

### Core (Sistema Base)
- Autenticación JWT
- Gestión de usuarios
- Permisos y roles
- Health checks

### Inventory (Inventario)
- Ubicaciones (Locations)
- Productos (Products)
- Materias primas (Raw Materials)
- Stock/Ledger
- Categorías, Colores, Tallas
- Dashboard de métricas

### Quotations (Cotizaciones) ✨ NUEVO
- Gestión completa de cotizaciones profesionales
- Cálculo automático IVA 19% (DIAN Colombia)
- Generación PDF con branding Magnus
- Estados FSM: DRAFT → SENT → ACCEPTED/REJECTED
- Lógica de pago inteligente según stock
- Referencia auto-generada: COT-YYYY-NNNN
- **Modelos:**
  - `Quotation`: Cotización con datos de cliente, términos, totales
  - `QuotationItem`: Líneas de productos cotizados
- **Endpoints:**
  - `GET /api/v1/quotations/` - Listar
  - `POST /api/v1/quotations/` - Crear
  - `GET /api/v1/quotations/{id}/` - Detalle
  - `POST /api/v1/quotations/{id}/send/` - Enviar
  - `POST /api/v1/quotations/{id}/accept/` - Aceptar
  - `POST /api/v1/quotations/{id}/reject/` - Rechazar
  - `GET /api/v1/quotations/{id}/pdf/` - Descargar PDF

### Sales (Ventas)
- Gestión de clientes
- (Futuro: Órdenes de venta)

---

## Tecnologías

### Frontend
- **Framework:** Angular 19
- **UI/UX:** Diseño premium con glassmorphism
- **Routing:** Angular Router
- **HTTP:** Interceptores JWT automáticos
- **Build:** Angular CLI + Vite/esbuild

### Backend
- **Framework:** Django 5.0
- **API:** Django REST Framework 3.15
- **Auth:** djangorestframework-simplejwt
- **Docs:** drf-spectacular (OpenAPI 3.0)
- **Admin:** django-jazzmin
- **Validación:** drf-standardized-errors
- **PDF:** ReportLab (cotizaciones)
- **FSM:** django-fsm (estados de cotizaciones)

### Base de Datos
- **Producción:** PostgreSQL 16
- **Desarrollo:** SQLite 3
- **ORM:** Django ORM
- **Migraciones:** Django migrations

### DevOps
- **Contenedores:** Docker + Docker Compose
- **Servidor Web:** Nginx (producción)
- **WSGI:** Gunicorn (futuro)

---

## Variables de Entorno

Ver [.env.example](file:///home/alexjut/proyectos/antigravity/.env.example) para todas las variables configurables.

### Críticas
- `DEBUG`: True/False
- `SECRET_KEY`: Clave secreta de Django
- `POSTGRES_HOST`: Hostname de PostgreSQL (activa modo producción)
- `REDIS_URL`: URL de Redis (activa caché Redis)

---

## URLs Principales

### API Endpoints
- **Auth:** `/api/v1/auth/login/`, `/api/v1/auth/refresh/`
- **Core:** `/api/v1/me/`, `/api/v1/health/`
- **Inventory:** `/api/v1/inventory/{locations,products,items,stock,...}/`
- **Quotations:** `/api/v1/quotations/` (ver detalle arriba)
- **Sales:** `/api/v1/sales/customers/`

### Documentación
- **Swagger UI:** `/api/schema/swagger-ui/`
- **ReDoc:** `/api/schema/redoc/`
- **Schema JSON:** `/api/schema/`

### Admin
- **Django Admin:** `/admin/`

---

## Seguridad

### CORS
- Permitido: `http://localhost`, `http://localhost:80`, `http://localhost:4200`
- Credentials: `false` (usando JWT en headers)

### CSRF
- Trusted Origins: `http://localhost`, `http://localhost:80`

### JWT
- Access Token: 60 minutos
- Refresh Token: 7 días
- Rotation: Habilitado
- Blacklist: Habilitado

---

## Deployment

### Desarrollo Local
```bash
# Backend
python3 manage.py runserver 0.0.0.0:8000

# Frontend
cd frontend && npm run start
```

### Docker (Producción)
```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar servicios
docker-compose down
```

---

## Próximos Pasos

1. Implementar módulo de órdenes de venta
2. Agregar reportes PDF
3. Implementar notificaciones en tiempo real (WebSockets)
4. Agregar módulo de producción
5. Implementar backup automático de base de datos
