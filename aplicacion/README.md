# Aplicación web

Flask, psycopg y Waitress, con plantillas HTML y CSS. Consultas parametrizadas y PostgreSQL real; registro de predios académicos, búsqueda por código o dirección y tabla de resultados. El rol web limita los permisos de escritura. Dependencias fijadas en `requirements.lock.txt`.

- [Abrir aplicación publicada](https://la-merced-predial-academico.onrender.com/).
- [Instalación, configuración local y ejemplos de uso](../documentacion/INICIO_RAPIDO.md).
- [Arquitectura, validaciones y pruebas](../documentacion/APLICACION_WEB.md).
- [Permisos de base](../base_datos/permisos/01_usuario_web.sql).
- [Ejemplo de variables sin credenciales reales](.env.example).

La muestra es sintética y las altas se guardan realmente en PostgreSQL. No se admiten datos personales ni direcciones reales. No se implementó mapa web: el mapa académico se demuestra en pgAdmin Geometry Viewer. Nunca incluir `.env.local`, `.env.web.local`, `.env.deploy` o archivos privados de `tmp/` en el repositorio.
