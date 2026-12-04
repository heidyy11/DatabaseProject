# Capturas adicionales solicitadas y pendientes

Las capturas ya existentes de Geometry Viewer y la web son reales y se conservan con fecha/entorno en el catálogo. El control de ventanas se detuvo al no poder verificar la URL del navegador en Windows. No se generaron imágenes de consola a partir de JSON ni se fabricaron pantallas de servicios. Este pendiente no invalida la ejecución SQL/API acreditada, pero sí deja incompleta esta parte de la solicitud de evidencias visuales.

## Neon

1. Ingresar en https://console.neon.tech con la cuenta del proyecto. Seleccionar `database_project` y la rama de producción del proyecto ya existente.
2. Capturar el resumen que identifica el proyecto y rama. Mantener cerrados Connect, contraseñas, credenciales y claves. No capturar cadenas de conexión completas.
3. En Tables/SQL Editor elegir la base **la_merced**, no neondb. Ejecutar las consultas de lectura de `base_datos/visualizacion/04_evidencia_entrega.sql` o los SQL canónicos. Capturar versión/conteos y una consulta económica con año visible.
4. Guardar originales en `evidencias/fase_07/` con fecha, pantalla y base identificadas. No publicar información privada accidentalmente visible.

## Render

1. Ingresar en https://dashboard.render.com, workspace `database_workspace`, servicio `la-merced-predial-academico`.
2. Capturar resumen/Events mostrando servicio, URL, deploy activo y commit. Puede capturarse el plan Free si aparece en esa vista.
3. No abrir Environment, secretos, facturación ni API Keys para las capturas. No reiniciar ni desplegar para obtener una imagen.
4. Si aparece de forma natural la pantalla de reactivación del sitio, capturarla y anotar hora. No es necesario provocar suspensión ni etiquetar una respuesta lenta como prueba de suspensión.

## PostgreSQL y Geometry Viewer

Ya hay capturas completas de ejecución local. Si se añaden nuevas: conectar con pgAdmin a la base adecuada, ejecutar el script 04 de evidencias y las ocho consultas. Para el mapa, abrir Query Tool nuevo y ejecutar `03_mapa_completo_coleccion.sql`; comprobar 651 objetos, pulsar icono geométrico de la columna `mapa_completo`, ampliar y Home. Capturar la pestaña con el nombre de conexión visible, sin diálogos de contraseña. Una captura local no se presentará como conexión Neon.

## Incorporación y actualización

Tras añadir imágenes reales al espacio de autoría, incorporar sus entradas en la lista CAPTURAS de `gestion/fase_07/generar_documentos.py`, ejecutar ese generador con `--solo-anexos` y volver a empaquetar/verificar. Así se preservan los campos que ya se hayan completado en el informe editable. Estos generadores de gestión pertenecen al espacio de autoría y no son necesarios para ejecutar la solución del ZIP. No sustituir archivos verificados por imágenes editadas que cambien resultados. Completar campos/video y retirar del listado solo pendientes realmente satisfechos.
