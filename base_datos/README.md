# PostgreSQL y PostGIS

[Guía de instalación completa y mapa](../documentacion/INICIO_RAPIDO.md) · [Diseño físico](../documentacion/IMPLEMENTACION_FISICA.md).

| Archivo o carpeta | Función |
| --- | --- |
| `entorno/levantar_local.py` | Preparar contenedor y configuración local propia; requiere Podman |
| `ddl/01_esquema.sql` | Extensión, esquemas, tablas, claves, restricciones e índices |
| `ddl/02_integridad.sql` | Reglas entre tablas y origen de datos |
| `ddl/03_vistas_cartograficas.sql` | Vistas de objetos y conteos |
| `carga/03_cargar_datos.sql` | Instantánea oficial de La Merced y muestra sintética independiente |
| `instalar.py` | Aplicación transaccional y comprobación de repetición idéntica |
| `entorno/preparar_web.py` | Configuración privada y permisos del rol web |
| `visualizacion/` | SQL de Geometry Viewer y conteos |

Orden SQL: esquema → integridad → vistas → carga. Se recomienda el instalador para conservar la atomicidad y las comprobaciones. Los generadores permiten reproducir el esquema desde `documentacion/modelo_datos.json` y la carga desde los datos/manifiestos conservados. No volver a aplicar la carga sobre nuevas altas legítimas.

Las [ocho consultas obligatorias](../consultas/README.md) y sus resultados se entregan por separado. El SQL que contiene geometrías queda sujeto a las [atribuciones y condiciones cartográficas](../datos/LICENCIAS_Y_ATRIBUCION.md).
