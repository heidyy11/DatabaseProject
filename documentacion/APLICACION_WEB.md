# Aplicación web: arquitectura, comportamiento y validación

2026-12-01. Fase 05 autorizada por «Perfecto, pasemos a la fase 5». Se implementan P-17/18/19/20/21/25, U-13/14/17 y D-06/07/09/10 en su componente web. El diseño y las ocho consultas aprobadas se reutilizan sin cambios a entidades o columnas.

## Arquitectura mínima

El navegador envía formularios HTML a Flask. Las rutas validan entradas y llaman al repositorio. Este abre una conexión psycopg con `merced_web`, ejecuta SQL con valores separados y confirma/revierte la transacción según el resultado. Jinja presenta las filas reales en HTML; no hay resultados estáticos ni una API simulada. Waitress sirve la aplicación local en Windows sin depurador.

| Componente | Responsabilidad |
| --- | --- |
| `aplicacion/__init__.py` | Fábrica Flask, rutas, CSRF, respuestas y errores |
| `configuracion.py` | Archivos privados/variables de entorno y opciones de sesión |
| `validaciones.py` | Dominios del formulario y normalización |
| `repositorio.py` | Lectura, alta atómica, fuente manual y pertenencia territorial |
| `templates/`, `static/estilos.css` | Presentación HTML en español, etiquetas accesibles y estilos adaptables |
| `consultas/01` y `02` | SQL canónico de listado y búsqueda ya validado en 04 |
| `base_datos/permisos/`, `entorno/preparar_web.py` | Preparar/verificar el usuario local con permisos limitados |

No se incorporaron ORM, microservicios, autenticación compleja, edición/borrado, registro de construcciones/avalúos ni mapa web. Las tareas adicionales conservan sus fases/autorizaciones. La guía Sites se aplicó en modalidad local, respetando el stack Flask y la restricción de publicación del usuario.

## Rutas y flujo de datos

| Método/ruta | Comportamiento |
| --- | --- |
| GET `/` | SQL-01: listado de predios del sector 008103 |
| GET `/?criterio=...&termino=...` | SQL-02: código exacto canónico o fragmento literal de dirección |
| GET `/predios/nuevo` | Formulario y nueve manzanas consultadas de PostgreSQL |
| POST `/predios/nuevo` | CSRF + validación + INSERT parametrizado, commit y redirección 303 al código creado |

El registro recoge código, dirección ficticia rotulada, identidad de manzana y área de terreno. `predio_id` se genera en PostgreSQL. El servidor obtiene la fuente `ACAD_REGISTRO_MANUAL_V1`; el cliente no puede escogerla ni enviar una identidad propia de predio. La manzana se valida en la sentencia de inserción contra el sector, evitando aceptar una referencia arbitraria. No se generan hijos obligatorios ni se asocia el predio con un lote o huella oficial.

La confirmación ocurre al salir correctamente del contexto de conexión, antes de redirigir. Un error provoca rollback. Reenviar el código ya registrado genera conflicto controlado, sin duplicar el predio. La búsqueda comparte la semántica SQL-02: código normalizado, fragmento literal, tildes conservadas y ausencia explícita.

## Dominios de entrada y errores

| Entrada | Validación del servidor |
| --- | --- |
| Código | Espacios exteriores eliminados, mayúsculas, `ACAD-P-[0-9]{4,25}`, máximo 32 caracteres y unicidad de base |
| Dirección | NFC, prefijo canónico DIRECCIÓN ACADÉMICA, referencia adicional, máximo 160 caracteres y una sola línea |
| Manzana | Identidad positiva BIGINT, existente y perteneciente al sector 008103 |
| Área | Decimal exacto, coma/punto admitidos, sin miles/exponentes, >0 y ≤9999999999,99, máximo dos decimales |
| Búsqueda | Criterio código/dirección y término no vacío de hasta 180 caracteres; sin parámetros ajenos/duplicados |
| Formulario | Campos permitidos, sin duplicados, token CSRF de la sesión y cuerpo máximo 16 KiB |

NaN/infinito/cero/negativos/desbordamiento y más decimales se rechazan antes del INSERT. La base mantiene sus CHECK/UNIQUE/FK como defensa final. La validación HTML facilita el uso, pero no sustituye la del servidor.

Respuestas: 200 lectura, 303 registro confirmado, 422 entradas no válidas, 409 código duplicado, 400 CSRF inválido, 413 cuerpo excesivo, 404/405 rutas/métodos y 503 datos no disponibles. Un error inesperado muestra 500 genérico. Los mensajes no contienen SQL, contraseñas ni trazas. Los registros de operación consignan la clase del error, no su texto completo ni valores de conexión.

## Seguridad y configuración proporcional

El preparador crea únicamente el rol local del proyecto con marca identificable; si el nombre pertenece a otro contexto se detiene. En reejecución no cambia contraseñas. Permisos: lectura de barrio/manzana/predio/fuente, INSERT de columnas requeridas de predio y uso de su secuencia. No se utiliza el administrador desde las rutas. Las fuentes y claves continúan protegidas por las restricciones/disparadores de 03.

La clave de sesión y la contraseña web se generan aleatoriamente en `.env.web.local`, excluido de entrega. Jinja escapa texto y atributos; la consulta trata comillas como datos. El token CSRF se verifica con comparación segura; cookies HttpOnly/SameSite=Lax, política de contenido sin scripts y cabeceras contra interpretación de contenido y marcos externos. `Secure` queda desactivado exclusivamente para HTTP local y deberá activarse al resolver HTTPS en 06.

Referencias primarias consultadas: [Flask: plantillas/escape](https://flask.palletsprojects.com/en/stable/quickstart/), [seguridad de Flask](https://flask.palletsprojects.com/en/stable/web-security/) y [Waitress en Windows](https://flask.palletsprojects.com/en/stable/deploying/waitress/). La aplicación usa versiones fijadas y comprobadas, no asume que un ejemplo de documentación acredita ejecución.

## Evidencia real y límites

[Pruebas funcionales](../evidencias/fase_05/PRUEBAS_APLICACION.json): **55 aprobadas, cero fallidas** mediante Flask test_client/WSGI y PostgreSQL real. Incluyen commit real por POST, lectura independiente, origen manual, ausencia de hijos, búsqueda, comillas/XSS, restricciones, errores y límites. Los fallos de operación de cuatro casos son inyección de excepciones declarada, sin detener servicios ajenos.

[Navegador real](../evidencias/fase_05/PRUEBA_NAVEGADOR.json): sobre Waitress local se observó el formulario, rechazo de área cero, alta válida, tabla resultante y búsqueda por código/dirección. El registro se verificó desde otra conexión. Las capturas son originales; el ancho observado fue 678 px, sin desbordamiento del documento y con desplazamiento dentro de la tabla. No se afirma una matriz completa de dispositivos; se ampliará la revisión integrada en 06.

Los dos predios de ensayo fueron confirmados y posteriormente retirados de forma controlada, con el administrador y condición exacta de identidad/código/dirección; no son datos permanentes ni una función de borrado de la aplicación. Se conservan los quince predios iniciales y los originales de 03/04. Las secuencias pueden dejar huecos normales.

Se entregan [instrucciones locales](../aplicacion/README.md), código, dependencias fijadas, permiso reproducible y evidencia. La evaluación de proveedores/compatibilidad PostGIS, publicación autorizada, reproducción en otro equipo y cierre integrado corresponden a fase 06. La grabación real del video sigue pendiente 07.
