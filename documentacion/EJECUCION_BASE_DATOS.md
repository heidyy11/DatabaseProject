# Conexión local de PostgreSQL/PostGIS y pgAdmin

La [guía de inicio](INICIO_RAPIDO.md) es la ruta vigente de instalación, carga, consultas, web y visualización.

Después de ejecutar el lanzador local:

| Campo de pgAdmin | Valor |
| --- | --- |
| Host | `127.0.0.1` |
| Puerto | `55433` |
| Base de mantenimiento | `la_merced` |
| Usuario | `merced_admin` |
| Contraseña | Valor generado localmente en `.env.local`; no se distribuye |

El lanzador genera `tmp/local/servidor_pgadmin.json` y `tmp/local/pgpass.conf`. Se puede importar el JSON desde la opción de importar servidores de pgAdmin, conservando los registros existentes; el PassFile corresponde al equipo que lo generó. No reutilizar las rutas o contraseñas de los autores.

Para ver el mapa, abrir una pestaña nueva de Query Tool y ejecutar [la colección completa](../base_datos/visualizacion/03_mapa_completo_coleccion.sql). Seleccionar la geometría `mapa_completo` y pulsar Home en Geometry Viewer. La colección contiene 651 objetos del sector; [capas y conteos](../base_datos/visualizacion/02_capas_y_conteos.sql) permite examinarlos por separado.

La evidencia de la reproducción histórica en puerto 55434 corresponde a una copia aislada del autor, no al puerto predeterminado de una instalación nueva. [Captura auténtica](../evidencias/fase_06/01_geometry_viewer_reproduccion.jpg).
