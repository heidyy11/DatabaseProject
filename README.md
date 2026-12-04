# Sistema de información predial de La Merced, Bogotá

Proyecto académico de Bases de Datos: PostgreSQL/PostGIS, consultas de avalúos y aplicación Flask.

**Autores:** Heidy Yuliana Lopez Saavedra y Miguel Angel Gomez Aguirre. Universidad Distrital Francisco José de Caldas.

## Acceso para el docente

- **[Informe académico final — PDF, cinco páginas](entregables/INFORME_ACADEMICO_FINAL.pdf)**. Incluye portada y referencias; no contiene anexos.
- **[Abrir la aplicación publicada](https://la-merced-predial-academico.onrender.com/)**. Búsqueda inicial: código `ACAD-P-0001` o dirección `M001`.
- **[Video de sustentación: enlace pendiente](video/README.md)**. Se añadirá el enlace real una vez publicado y comprobado su acceso.
- **[Instalación, uso y mapa en pgAdmin](documentacion/INICIO_RAPIDO.md)**.

## Entregables del taller

| Entregable | Abrir |
| --- | --- |
| Informe breve | [PDF final](entregables/INFORME_ACADEMICO_FINAL.pdf) |
| Diagrama entidad-relación | [Imagen](diagramas/modelo_er.png) · [SVG ampliable](diagramas/modelo_er.svg) · [Fuente Mermaid](diagramas/modelo_er.mmd) |
| Modelo conceptual y relacional | [Conceptual](documentacion/MODELO_CONCEPTUAL.md) · [Relacional](documentacion/MODELO_RELACIONAL.md) |
| Diccionario de datos | [Entidades, atributos, tipos y restricciones](documentacion/DICCIONARIO_DATOS.md) |
| Evidencia de normalización | [Dependencias funcionales, claves y demostración 1FN–3FN](documentacion/NORMALIZACION.md) |
| Creación de PostgreSQL/PostGIS | [Esquema](base_datos/ddl/01_esquema.sql) · [Integridad](base_datos/ddl/02_integridad.sql) · [Vistas](base_datos/ddl/03_vistas_cartograficas.sql) |
| Carga y datos de muestra | [Carga SQL](base_datos/carga/03_cargar_datos.sql) · [Muestra sintética](datos/muestra/muestra_academica.json) · [Procedencia y licencias](datos/README.md) |
| Ocho consultas SQL | [Índice y parámetros](consultas/README.md) · [Explicación y validación](documentacion/CONSULTAS_SQL.md) |
| Resultados ejecutados | [CSV/JSON y capturas](evidencias/README.md) |
| Código de la aplicación | [Carpeta de código](aplicacion/) · [Funcionamiento](documentacion/APLICACION_WEB.md) |
| Enlace e instrucciones de ejecución | [Web publicada](https://la-merced-predial-academico.onrender.com/) · [Reproducción local](documentacion/INICIO_RAPIDO.md) |
| Video individual, máximo cinco minutos | [Estado y enlace de sustentación](video/README.md) |
| PostGIS y Geometry Viewer | [Captura auténtica](evidencias/fase_06/01_geometry_viewer_reproduccion.jpg) · [SQL del mapa completo](base_datos/visualizacion/03_mapa_completo_coleccion.sql) |

## Alcance y datos

La delimitación operativa es el sector catastral **008103 LA MERCED, Santa Fe**. Se conservan un sector, nueve manzanas, 125 lotes y 516 huellas oficiales: **651 geometrías**. No se carga toda Bogotá.

La muestra independiente tiene **15 predios, ocho construcciones y 15 avalúos de 2026, todos sintéticos**. No representa valores oficiales ni relaciona avalúos ficticios con lotes reales. Las altas de la web se guardan realmente en PostgreSQL de Neon y pueden cambiar los conteos iniciales.

El mapa se muestra en **pgAdmin Geometry Viewer** con PostGIS. La aplicación web ofrece registro y búsqueda; no incluye mapa web. Los archivos técnicos se entregan por separado del informe principal.

## Organización

```text
entregables/    Informe académico final
diagramas/     Modelo ER y fuente editable
documentacion/ Modelo, diccionario, normalización, consultas y ejecución
base_datos/    Creación, integridad, carga, permisos y visualización
datos/         Muestra sintética y cartografía oficial con manifiestos
consultas/     Ocho consultas SQL y ejecutor
aplicacion/    Flask, HTML/CSS y dependencias del despliegue
investigacion/ Fuentes y delimitación
evidencias/    Resultados reales, pruebas y capturas
pruebas/       Verificación de base, consultas y aplicación
video/         Enlace de sustentación y estado de acceso
```

## Acceso y disponibilidad

Render aloja la web y Neon conserva PostgreSQL. Según [las condiciones de Render Free](https://render.com/docs/free), el servicio puede suspenderse tras 15 minutos sin tráfico y tardar aproximadamente un minuto en reactivarse. La espera no borra los datos de Neon. Abrir el sitio con anticipación; se incluye una alternativa local reproducible. Las condiciones fueron revisadas el 2026-12-04.

Las [evidencias](evidencias/README.md) distinguen pruebas locales, resultados remotos y capturas históricas. El enlace de video y las nuevas capturas de las consolas Neon/Render siguen pendientes; no se anuncian como completados.

La atribución y las condiciones de la cartografía, incluido el SQL que contiene geometrías, están en [LICENCIAS_Y_ATRIBUCION](datos/LICENCIAS_Y_ATRIBUCION.md). La discrepancia CC BY/CC BY-SA de manzana se conserva y se trata mediante las condiciones documentadas.

Los archivos de aplicación, las dependencias y `render.yaml` mantienen el contenido de la versión desplegada. No se distribuyen contraseñas, tokens ni configuraciones privadas.
