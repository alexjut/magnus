# Guía Rápida de Configuración Magnus ERP

## 🚀 Inicio Rápido

### Desarrollo Local (Recomendado para desarrollo activo)

```bash
# 1. Backend
python3 manage.py runserver 0.0.0.0:8000

# 2. Frontend (en otra terminal)
cd frontend && npm run start

# 3. Acceder a la aplicación
# Frontend: http://localhost:4200
# Backend API: http://localhost:8000
```

### Docker (Producción/Testing completo)

```bash
# 1. Iniciar todos los servicios
docker-compose up -d

# 2. Ver logs
docker-compose logs -f

# 3. Acceder a la aplicación
# Frontend: http://localhost
# Backend API: http://localhost:8001
# pgAdmin: http://localhost:5051
```

---

## 📋 Documentación Completa

| Documento | Descripción | Ubicación |
|-----------|-------------|-----------|
| **ARCHITECTURE.md** | Diagramas, IPs fijas, flujos de datos | [Ver aquí](file:///home/alexjut/proyectos/antigravity/ARCHITECTURE.md) |
| **CREDENTIALS.md** | Usuarios y contraseñas (confidencial) | [Ver aquí](file:///home/alexjut/proyectos/antigravity/.agent/CREDENTIALS.md) |
| **.env.example** | Template de variables de entorno | [Ver aquí](file:///home/alexjut/proyectos/antigravity/.env.example) |

---

## 🌐 URLs e IPs Fijas

### Desarrollo Local
- Frontend: `http://localhost:4200`
- Backend: `http://localhost:8000`
- Base de datos: SQLite (archivo local)

### Docker (IPs Fijas)
- Frontend (Nginx): `172.20.0.10` → `http://localhost:80`
- Backend (Django): `172.20.0.20` → `http://localhost:8001`
- PostgreSQL: `172.20.0.30` → `localhost:5432`
- Redis: `172.20.0.40` (interno)
- pgAdmin: `172.20.0.50` → `http://localhost:5051`

---

## 👤 Usuarios del Sistema

> [!IMPORTANT]
> **Usuarios Oficiales Permanentes**  
> Estos usuarios SIEMPRE deben existir en el sistema.

### Usuario Principal - Alex
- **Email:** `alexjut@magnus.com`
- **Contraseña:** `alexjut1030`
- **Permisos:** Superusuario completo
- **Uso:** Administrador principal del sistema

### Usuario Secundario - Leo
- **Email:** `leo@magnus.com`
- **Contraseña:** `leo123`
- **Permisos:** Superusuario completo
- **Uso:** Administrador secundario del sistema

### pgAdmin (Administración DB)
- **Email:** `alexjut@magnus.com`
- **Contraseña:** `alexjut1030`
- **URL:** `http://localhost:5051`

### PostgreSQL
- **Usuario:** `postgres`
- **Contraseña:** `postgres`
- **Puerto:** `5432`

---

## ⚙️ Comandos Útiles

### Django
```bash
# Configurar usuarios oficiales del sistema
python manage.py setup_users

# Crear superusuario adicional (si necesario)
python manage.py createsuperuser --email nuevo@magnus.com

# Migraciones
python manage.py makemigrations
python manage.py migrate

# Shell
python manage.py shell
```

### Docker
```bash
# Ver IPs asignadas
docker network inspect magnus_network

# Reiniciar servicio específico
docker-compose restart web

# Ver logs de un servicio
docker-compose logs -f web

# Reconstruir imágenes
docker-compose build --no-cache
```

---

## 📦 Estructura del Proyecto

```
antigravity/
├── ARCHITECTURE.md       # 📐 Arquitectura completa
├── .agent/
│   └── CREDENTIALS.md    # 🔒 Credenciales (no en Git)
├── .env.example          # 📝 Template de variables
├── .env.local            # 🔧 Config desarrollo local
├── docker-compose.yml    # 🐳 Orquestación con IPs fijas
├── config/
│   └── settings.py       # ⚙️ Configuración Django
├── frontend/
│   └── src/
│       └── environments/ # 🌍 Configuración Angular
├── inventory/            # 📦 Módulo inventario
├── quotations/           # 💰 Módulo cotizaciones
└── sales/                # 🛒 Módulo ventas
```

---

## ✅ Checklist Post-Instalación

- [ ] Configurar usuarios oficiales: `python manage.py setup_users`
- [ ] Probar login con `alexjut@magnus.com` en `http://localhost:4200`
- [ ] Probar login con `leo@magnus.com` en `http://localhost:4200`
- [ ] Verificar que las APIs responden en `/api/v1/health/`
- [ ] Probar Docker Compose: `docker-compose up -d`
- [ ] Verificar IPs fijas: `docker network inspect magnus_network`
- [ ] Acceder a pgAdmin en `http://localhost:5051`

---

## 🆘 Solución de Problemas

### El frontend no conecta con el backend
- **Local:** Verificar que `environment.ts` use `http://localhost:8000`
- **Docker:** Verificar que `environment.ts` use `http://localhost:8001`

### Error al iniciar Docker
```bash
# Limpiar todo y reiniciar
docker-compose down -v
docker-compose up -d --build
```

### Migraciones pendientes
```bash
python manage.py migrate
```

---

Para más detalles, consulta [ARCHITECTURE.md](file:///home/alexjut/proyectos/antigravity/ARCHITECTURE.md)
