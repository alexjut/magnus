# Magnus ERP: Deployment & Architecture Blueprint

Este documento detalla la re-organización arquitectónica realizada, la configuración de ambientes y el plan de despliegue para exposición pública.

## 1. Limpieza y Orden Arquitectónico (Paso 1)
Se han eliminado todos los archivos temporales de diagnóstico y restos de pruebas (`test_results.txt`, `debug_fsm.py`, etc.).
La nueva estructura lógica es:
- `/deploy`: Centro de comando para infraestructura.
  - `/envs`: Configuraciones para Dev, Staging y Prod.
  - `/nginx`: Configuración de servidor para producción.
  - `/scripts`: Automatización de servidores y CI/CD.
- `/openspec`: Especificaciones de funcionalidades aprobadas.
- `/accounting`, `/inventory`, `/sales`, `/company`: Módulos de dominio backend.

## 2. Ambientes de Ejecución (Paso 2)
Se han configurado tres ambientes profesionales:
1. **DEV**: Persistencia en SQLite, debug activo. Para cambios rápidos.
2. **STAGING**: Réplica de producción. Usa PostgreSQL y Redis en Docker. Sirve para QA final antes de subir a producción.
3. **PROD**: Seguridad máxima. SSL forzado, Cookies seguras, HSTS y configuraciones de base de datos de alto rendimiento.

### Estrategia de Git Recomendada
- `develop`: Rama base para nuevos features.
- `staging`: Rama para pruebas finales (despliega automáticamente a servidor de staging).
- `main`: Rama de producción (despliega solo versiones estables y aprobadas).

## 3. Exposición Pública y Dominio (Paso 3)
Para exponer Magnus ERP en `tudominio.com/app`:
- **Nginx como Proxy**: Hemos preparado `deploy/nginx/magnus.conf`. Este archivo redirige el tráfico de `/app/` al frontend de Angular y `/api/` al backend de Django.
- **Base HREF**: Al compilar el frontend, usaremos `ng build --base-href /app/`.
- **SSL**: Se recomienda usar `Certbot` con Nginx para obtener certificados gratuitos de Let's Encrypt.

## 4. Análisis de Skills Requeridos
Para que Magnus sea un ERP de clase mundial, propongo implementar los siguientes "Skills" internos:
1. **PUC-Colombia-Expert**: Automatización de asientos contables bajo normas NIIF locales.
2. **Inventory-Optimization**: Algoritmos de reabastecimiento automático (ya iniciado con las alertas de stock).
3. **RBAC-Manager**: Gestión fina de permisos por rol (Vendedor, Contador, Bodeguero).
4. **DevOps-Automation**: Gestión de contenedores y backups automáticos de la DB.

---
**PRÓXIMOS PASOS RECOMENDADOS:**
1. Inicializar el repositorio Git remoto.
2. Configurar el primer servidor con Docker.
3. Decidir si el dominio se usará con subdominio (ej: `app.tudominio.com`) o subcarpeta (ej: `tudominio.com/app`). Recomiendo subdominio por simplicidad técnica, pero ambos son viables con la configuración entregada.
