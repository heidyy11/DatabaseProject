# Diagrama del modelo

Fase 02, 2026-11-29. Diseño de diez entidades, 56 atributos y quince relaciones. No representa una base implementada ni una captura de pgAdmin.

- [SVG ampliable](modelo_er.svg): exportación vectorial legible con atributos, claves y todas las relaciones.
- [PNG](modelo_er.png): vista previa rasterizada del mismo SVG, inspeccionada visualmente.
- [Mermaid](modelo_er.mmd): fuente textual de pata de cuervo; `||--o{` significa exactamente un padre y cero o muchas hijas. Se usa prefijo `predial_`/`cartografia_` en lugar del punto de esquema.

La fuente estructural es [modelo_datos.json](../documentacion/modelo_datos.json). El [generador](../gestion/fase_02/generar_artefactos.py) lee ese archivo y produce diccionario, modelo relacional, Mermaid y SVG; no contiene una segunda definición de entidades. Para actualizar, editar el JSON y los documentos razonados afectados, ejecutar `python gestion/fase_02/generar_artefactos.py` desde la raíz del proyecto, regenerar PNG con un rasterizador SVG y volver a revisar las relaciones/normalización.

El PNG se produjo con sharp del runtime disponible, a partir de SVG; no se afirma que Mermaid haya sido renderizado por ese programa. El SVG puede abrirse directamente en un navegador sin instalar dependencias del proyecto. Las tablas azules son referencias oficiales, violetas académicas, amarilla catálogo y verde fuente. Flechas hacia la hija; el significado completo de nulabilidad/claves está en el [diccionario](../documentacion/DICCIONARIO_DATOS.md).
