# Condiciones de uso de cartografía en el despliegue

Revisión: **2026-12-02**, fase 06. A-14/PEN-14 registraban CC BY en el catálogo y CC BY-SA en IDECA. Se vuelve a identificar [manzana en IDECA](https://ideca.gov.co/mapas/mapas-tematicos/manzana), cuya ficha enlaza el mismo conjunto en Datos Abiertos y publica CC BY-SA 4.0; el catálogo conservado de la captura indica CC BY 4.0.

## Decisión operativa explícita

Las dos licencias publicadas permiten copiar y adaptar con condiciones. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es) requiere atribución, referencia de licencia y cambios; [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) añade CompartirIgual para las contribuciones derivadas que se compartan. **Aplicar ambas condiciones permite tratar la discrepancia sin declarar que una etiqueta es la correcta.** Esta es una decisión de implementación conservadora, no una aclaración emitida por UAECD ni una certificación jurídica de sus metadatos.

Para la transferencia al PostgreSQL del proyecto en Neon y cualquier redistribución posterior de la extracción de manzana:

1. Conservar los dos registros de licencia, sus fechas, páginas y hashes; no cambiar el valor histórico PENDIENTE de la fuente en la muestra ni inventar una licencia oficial unificada.
2. Identificar a UAECD como responsable de la cartografía, enlazar los portales y las licencias, indicar el sector/captura y describir selección, transformación de formato y CRS. No sugerir respaldo de las entidades.
3. Aplicar CC BY-SA 4.0 a las contribuciones cartográficas derivadas de manzana que se redistribuyan, conservando atribución y condiciones de origen. No extender esa declaración al código independiente de la aplicación.
4. Subir al repositorio público solo el código seleccionado y el aviso; sin ficheros cartográficos, volcados SQL con geometrías, credenciales ni archivos originales de investigación. La base remota contiene el contexto y la muestra; las rutas públicas no exponen descarga de geometrías.
5. Publicar [fuentes y licencias](../aplicacion/static/FUENTES_Y_LICENCIAS.txt) desde el pie de la aplicación y conservar el aviso en el candidato. En el futuro paquete académico deberán respetarse estas condiciones al incluir datos; esa selección final corresponde a 07.

**Resultado:** PEN-14 queda **tratado operativamente mediante cumplimiento de ambas condiciones** para esta ruta. La discrepancia A-14 permanece documentada y sin confirmación del responsable. Se supera la suspensión de transferencia basada solo en la diferencia de etiquetas al aplicar sus condiciones conjuntamente; no se elimina el registro ni se cambia silenciosamente el modelo. Si aparecen términos adicionales incompatibles, revisar la transferencia antes de continuar.

El consentimiento del usuario para usar los servicios y mantener `heidyy11/DatabaseProject` público se conserva por separado de estas condiciones. No modifica el permiso para planes de pago ni autoriza una fase posterior.

## Actualización de entrega académica — 2026-12-04

El usuario eligió centralizar la entrega académica en el repositorio existente. La restricción del punto 4 describe el repositorio mínimo de despliegue de fase 06; en fase 07 se amplía la selección a los scripts SQL de carga, la muestra y la instantánea cartográfica necesaria para reproducir el proyecto. Se conservan atribución, metadatos, discrepancia y condiciones CC BY/CC BY-SA indicadas arriba. Esta ampliación no autoriza publicar credenciales, propietarios o datos personales, ni cambia la licencia del código independiente. Los archivos de ejecución y configuración desplegados se preservan.
