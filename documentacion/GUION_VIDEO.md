# Guion de sustentación

Autores: Persona 1 [NOMBRE COMPLETO]; Persona 2 [NOMBRE COMPLETO]. Duración prevista: **4:40 a 5:00**, incluidos cambios de pantalla. Ensayar con cronómetro; no dar por probada la duración de una grabación inexistente.

**Modalidad:** el libreto principal se distribuye entre dos personas por petición del usuario. La guía exige video individual, máximo cinco minutos. Para cumplir literalmente, cada estudiante puede usar la adaptación individual completa del final; si se pretende entregar una sola grabación conjunta, confirmar su aceptación con el docente. No basta que cada persona grabe solamente la mitad del contenido.

## Preparación fuera de cámara

Abrir la web con anticipación por la reactivación de Render. Preparar ER ampliado, pgAdmin con base y versión visibles, conteos, mapa completo y SQL-06/07 con vigencia 2026. Tener formulario y búsqueda listos. En una copia local de demostración usar un código académico que no exista, por ejemplo ACAD-P-990007901; dirección DIRECCIÓN ACADÉMICA VIDEO (FICTICIA); área 150.20 y manzana disponible. No grabar contraseñas, archivos .env ni paneles de credenciales. Las altas se guardan realmente; usar una copia de ensayo para no alterar la muestra pública. Mostrar el navegador local como local, sin presentarlo como Render.

## Libreto para Persona 1 y Persona 2

### 0:00-0:30 — Persona 1: barrio y objetivo

Pantalla: título y mapa completo.

«Somos [NOMBRE 1] y [NOMBRE 2]. Presentamos un sistema predial académico de La Merced, Bogotá. Usamos como delimitación operativa el sector catastral 008103, en Santa Fe. La solución relaciona barrio, manzanas, predios, construcciones y avalúos, y permite registrar y buscar predios en PostgreSQL.»

### 0:30-1:00 — Persona 2: fuentes y naturaleza

Pantalla: ficha de fuentes y distinción oficial/sintético.

«La cartografía procede de UAECD mediante IDECA y Datos Abiertos Bogotá. Conservamos fecha, fuente y transformaciones. Hay nueve manzanas, 125 lotes y 516 huellas oficiales. Los quince predios, ocho construcciones académicas y sus avalúos son sintéticos. No representan valores oficiales ni se vinculan a lotes reales.»

### 1:00-1:30 — Persona 1: modelo

Pantalla: ER, enfocar recorrido barrio-manzana-predio.

«El modelo tiene diez tablas y dos esquemas. Predial contiene la muestra académica; cartografía conserva lotes y huellas oficiales. Cada predio pertenece a una manzana y puede tener varias construcciones y avalúos. Cada avalúo guarda valor, vigencia y fuente. Las claves foráneas preservan esas relaciones.»

### 1:30-2:00 — Persona 2: normalización

Pantalla: ejemplo de dependencias funcionales.

«En primera forma normal separamos las colecciones de construcciones y avalúos. Para segunda, dirección y área dependen del predio completo, no de la pareja predio-año. Para tercera, los datos de barrio, uso y fuente se almacenan en sus propias tablas. La combinación predio-vigencia es única y evita duplicar el avalúo anual.»

### 2:00-2:30 — Persona 1: tablas y carga

Pantalla: pgAdmin, versión y conteos; carpeta DDL/carga.

«Estos son los conteos ejecutados en PostgreSQL. Los scripts crean claves y restricciones y cargan una instantánea oficial acotada a La Merced, más la muestra reproducible con semilla 8103. La carga es transaccional y está protegida frente a reejecuciones que pudieran sobrescribir altas posteriores.»

### 2:30-3:00 — Persona 2: mapa PostGIS

Pantalla: una fila con 651 objetos y Geometry Viewer completo.

«PostGIS conserva 651 geometrías válidas en SRID 4326. Esta consulta las reúne con ST_Collect y Geometry Viewer muestra el sector completo con divisiones internas. El fondo OpenStreetMap es contextual. No cargamos toda Bogotá ni unimos predios académicos a coordenadas reales. Esta pantalla corresponde a la conexión que indica pgAdmin.»

### 3:00-3:30 — Persona 1: avalúos por vigencia

Pantalla: ejecutar SQL-06, mostrar parámetro 2026 y fuente sintética.

«La consulta seis obtiene el avalúo de cada predio para la vigencia seleccionada. En 2026 devuelve los quince avalúos de la muestra. El filtro anual evita sumar periodos diferentes. Un predio sin avalúo conserva su ausencia como NULL; no se inventa un valor cero.»

### 3:30-4:00 — Persona 2: agregación económica

Pantalla: ejecutar SQL-07, sumas y promedios por manzana.

«La consulta siete calcula suma y promedio por manzana para ese mismo año, sin unir construcciones que multipliquen importes. Los quince avalúos sintéticos suman 8.232.542.000 pesos. Las manzanas sin muestra permanecen visibles. El paquete incluye las ocho consultas, parámetros, explicaciones y resultados ejecutados.»

### 4:00-4:30 — Persona 1: formulario y persistencia

Pantalla: entorno de demostración identificado, registrar el código preparado y observar confirmación.

«La aplicación usa Flask y consultas parametrizadas con un usuario limitado. Registro este predio ficticio. El servidor valida código, dirección, manzana y área positiva; PostgreSQL también aplica restricciones. La confirmación aparece después de guardar la transacción. No se trata de una tabla con resultados fijos.»

### 4:30-5:00 — Persona 2: búsqueda, publicación y cierre

Pantalla: buscar el registro recién creado; mostrar tabla. Al final, URL publicada.

«Buscamos el código registrado y aparece desde la base; también podemos buscar por dirección. La web publicada está en Render y PostgreSQL en Neon. Render gratuito puede requerir una espera inicial al reactivarse. Entregamos informe, modelos, scripts, datos identificados, resultados y ejecución local de respaldo.»

## Adaptación individual conforme a la guía

Una sola persona realiza todos los bloques anteriores, sustituyendo «Somos» por «Soy [NOMBRE]» y «presentamos/usamos» por «presento/utilizo» cuando corresponda. Mantener los diez segmentos y el orden, sin anunciar el relevo entre personas. El contenido total está pensado para cinco minutos; reducir frases durante el ensayo si los clics consumen más tiempo. Distribución exigida:

| Tiempo | Qué explicar y mostrar |
| --- | --- |
| 0:00-1:00 | Objetivo, La Merced, fuentes y separación oficial/sintético |
| 1:00-2:00 | ER, relaciones y ejemplo 1FN/2FN/3FN |
| 2:00-3:00 | Tablas, carga reproducible y mapa pgAdmin |
| 3:00-4:00 | SQL-06/07, vigencia y agregación sin duplicar |
| 4:00-5:00 | Alta real, búsqueda, tabla y enlace publicado |

## Verificación de la grabación real

Completar nombres. Grabar con voz e interfaz legibles. Comprobar duración real ≤5:00, cinco temas presentes, ausencia de credenciales y enlace accesible al docente. Pegar el enlace en `entregables/ENLACES.md`. El guion no equivale a video realizado ni a prueba de acceso.
