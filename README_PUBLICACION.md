# Aplicación académica de La Merced

Código del componente web para su despliegue en Render con PostgreSQL/PostGIS en Neon. Formulario de registro, búsqueda por código/dirección y tabla con persistencia real. Los predios y direcciones son ficticios y no identifican inmuebles reales.

Instalar aplicacion/requirements.lock.txt y ejecutar python -m aplicacion. Configurar por entorno PGHOST, PGPORT, PGDATABASE, WEB_PGUSER, WEB_PGPASSWORD, APP_SECRET_KEY, APP_COOKIE_SECURE, WEB_PGSSLMODE y APP_TRUSTED_HOSTS; APP_HOST=0.0.0.0 y el PORT asignado por el proveedor. La base y el rol limitado se preparan separadamente mediante los scripts del proyecto académico.

Este componente no incluye credenciales, datos, archivos cartográficos, volúmenes ni entorno virtual, y no sustituye el paquete académico final. Fuentes y condiciones del contexto: [aviso](aplicacion/static/FUENTES_Y_LICENCIAS.txt).
