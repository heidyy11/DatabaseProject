# Ejecución y uso de la entrega

## Abrir la aplicación publicada

Acceder a https://la-merced-predial-academico.onrender.com/. Si Render muestra reactivación, esperar y volver a intentar. La suspensión por inactividad afecta al proceso web; los datos permanecen en PostgreSQL de Neon. La disponibilidad futura depende del proveedor.

1. **Ver todos:** muestra la tabla de predios almacenados.
2. **Buscar por código:** seleccionar código e introducir `ACAD-P-0001`.
3. **Buscar por dirección:** seleccionar dirección e introducir `M001`, que corresponde a cinco registros de la muestra inicial.
4. **Registrar:** utilizar un código nuevo, por ejemplo `ACAD-P-2026120401` si está disponible; dirección `DIRECCIÓN ACADÉMICA DEMOSTRACIÓN 01 (FICTICIA)`, área `150.50` y una manzana del selector. Guardar crea un registro real y muestra su búsqueda. Si ya existe el código, elegir otro. No ingresar datos personales o de inmuebles reales.

El formulario registra predios, no construcciones ni avalúos. No ofrece edición o eliminación pública. Los nuevos predios pueden no tener avalúo.

## Reproducir en local

Ruta comprobada en Windows con Python 3.14 y Podman/WSL. Requiere Python, Podman con su máquina iniciada, puertos 55433 y 5055 libres, y pgAdmin para el visor. La instalación de esas herramientas del sistema es previa. La primera descarga de la imagen PostGIS requiere red.

Clonar o descargar este repositorio y abrir PowerShell **en su carpeta raíz**, donde se encuentra `render.yaml`. Ejecutar en orden y continuar únicamente si cada paso termina correctamente:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r aplicacion\requirements.lock.txt
.\.venv\Scripts\python.exe base_datos\entorno\levantar_local.py
.\.venv\Scripts\python.exe base_datos\ddl\generar_ddl.py
.\.venv\Scripts\python.exe base_datos\carga\preparar_datos.py
.\.venv\Scripts\python.exe base_datos\instalar.py
.\.venv\Scripts\python.exe consultas\ejecutar.py
.\.venv\Scripts\python.exe base_datos\entorno\preparar_web.py
.\.venv\Scripts\python.exe -m aplicacion
```

Abrir http://127.0.0.1:5055/. Detener la aplicación con Ctrl+C. Los scripts generan credenciales locales propias en `.env.local` y `.env.web.local` y archivos privados bajo `tmp/`; no necesitan claves de los autores. No publicar esos archivos. No repetir la carga inicial después de nuevas altas: el instalador rechaza diferencias para protegerlas.

Los generadores usan la instantánea conservada y la semilla 8103. **No añadir `--descargar`**; la muestra y los archivos originales ya se entregan. El instalador aplica esquema, integridad, vistas y carga en una transacción. El SQL de permisos web se aplica mediante `preparar_web.py`. No se requiere QGIS para esta ruta.

## Ver todo La Merced en Geometry Viewer

1. En pgAdmin, registrar una conexión local: host `127.0.0.1`, puerto `55433`, base `la_merced`, usuario `merced_admin`. La contraseña es la generada localmente en `.env.local`, no una contraseña pública compartida. El lanzador también prepara `tmp/local/servidor_pgadmin.json` y su PassFile; si se importa, conservar los servidores existentes.
2. Abrir **una pestaña nueva de Query Tool** sobre `la_merced`.
3. Abrir y ejecutar completo [03_mapa_completo_coleccion.sql](../base_datos/visualizacion/03_mapa_completo_coleccion.sql).
4. En **Data Output**, debe aparecer una fila con `objetos_incluidos = 651`. Pulsar el icono de geometría del encabezado `mapa_completo`.
5. Ampliar **Geometry Viewer** y pulsar **Home**, la casita, para ajustar la extensión. Si conserva un rectángulo anterior, abrir otra pestaña nueva de Query Tool y repetir.
6. Para atributos individuales y conteos, ejecutar [02_capas_y_conteos.sql](../base_datos/visualizacion/02_capas_y_conteos.sql).

Una fila con `ST_Collect` reúne las 651 geometrías; no representa un solo lote. El fondo OpenStreetMap es contextual y se obtiene por red. Las geometrías almacenadas pertenecen al sector seleccionado. [Captura local real](../evidencias/fase_06/01_geometry_viewer_reproduccion.jpg).

## Consultas y pruebas

Las [ocho consultas](../consultas/README.md) pueden ejecutarse en Query Tool, modificando únicamente sus CTE de parámetros. El ejecutor Python exporta resultados reales en `evidencias/consultas/`. Las fichas explican vigencias, valores NULL y agregaciones económicas.

En una **copia local de prueba**, una vez instalada y preparado el rol web:

```powershell
.\.venv\Scripts\python.exe pruebas\validar_fase_03.py
.\.venv\Scripts\python.exe pruebas\validar_fase_04.py
.\.venv\Scripts\python.exe pruebas\validar_fase_05.py
```

Son pruebas con escrituras de ensayo y reversión/limpieza propia; no se deben ejecutar contra la web pública ni contra una base con trabajo que se quiera conservar. Las evidencias ya entregadas acreditan 45 + 102 + 55 casos y la prueba de persistencia documentada. Esta reorganización documental no supone una nueva ejecución de esas suites ni prueba en otro equipo físico.

## Despliegue conservado

Render usa `pip install -r aplicacion/requirements.lock.txt` y `python -m aplicacion`, desde la raíz. Las rutas y los archivos existentes de ejecución se conservan. Las variables privadas de Neon y Render no forman parte de la entrega. No se necesita acceso administrativo a las cuentas de los autores para consultar la web o reproducir el sistema localmente.
