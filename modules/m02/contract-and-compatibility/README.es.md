# Contrato y compatibilidad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar un cambio compatible de uno que rompe el contrato y elegir dónde va la versión

## Prerrequisitos

[Un solo formato de error](../one-error-format/README.es.md), con operaciones y errores en tu `docs/api.md`, y el servicio en ejecución.

## Conceptos

Un contrato es todo aquello de lo que un cliente puede depender: direcciones, métodos, campos, estados y lo que significan. Tu código lo cambias en un commit. No puedes cambiar el programa de otra persona, y a veces ni sabes que existe.

Para clasificar un cambio, imagina un cliente escrito el mes pasado que nadie va a tocar. ¿Sigue funcionando?

| Compatible | Rompe el contrato |
|---|---|
| Una operación nueva | Quitar o renombrar una operación o un campo |
| Un campo nuevo y opcional en la petición | Un campo nuevo y obligatorio en la petición |
| Un campo nuevo en la respuesta | El mismo campo o estado con otro significado |

La primera columna tiene una condición: los clientes deben ignorar lo que no conocen. Escríbelo en el contrato, porque es un deber del otro lado.

¿Dónde va la versión? La versión del servicio, como `0.1.0`, dice qué código se está ejecutando. Antes de 1.0, [Semantic Versioning](https://semver.org/) dice que cualquier cosa puede cambiar, así que un cambio que rompe solo necesita una línea clara en el changelog. Después de 1.0, Stockhouse conserva las direcciones antiguas y pone el contrato nuevo al lado, en `/v2`. No hay `/v1` en las primeras direcciones, porque pueden quedarse como están cuando llegue `/v2`. El precio de `/v2` es real, porque dos contratos deben funcionar y probarse al mismo tiempo. Otros lugares para la versión están en [estrategias de versionado de API](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m09/versioning-strategies/README.es.md), que es opcional.

## Ejemplos

Tu `docs/api.md` es un plan. El contrato de la versión en ejecución está en `/openapi.json`, que FastAPI escribe a partir de tu código. Guarda esto como `operations.py` en `my-stockhouse` y ejecútalo con el servicio iniciado:

```python
import json
import urllib.request

contract = json.load(urllib.request.urlopen("http://127.0.0.1:8000/openapi.json"))
print("version", contract["info"]["version"])
for path, methods in contract["paths"].items():
    for method, operation in methods.items():
        print(method.upper(), path, *sorted(operation["responses"]))
```

```bash
python operations.py
```

## Resultados esperados

```text
version 0.1.0
GET /health 200
GET /ready 200 503
```

Esto se ejecutó en Linux con PostgreSQL 17 en Docker. Dos de las diez operaciones planeadas existen, con los estados planeados. Las otras ocho son promesas, así que el plan necesita una columna que diga desde cuándo funciona cada una: 0.1 para esas dos y 0.3 para las demás. Una página que mezcla promesas y hechos hace que alguien llame a una ruta que no existe. Añade la columna y borra `operations.py` o déjalo fuera del commit.

## Errores comunes

Mirar solo los nombres: un campo con el mismo nombre y otro significado rompe al cliente en silencio, y ese es el peor caso. Crear un `/v2` para cada cambio pequeño: pronto mantienes cinco contratos. Decir "nadie usa este campo" sin tener cómo saberlo.

## Seguridad

A veces la seguridad debe romper el contrato. Desde 0.4, operaciones que estaban abiertas preguntarán quién llama y responderán 401 sin un inicio de sesión. Es un cambio que rompe, y es correcto hacerlo antes de 1.0 y anunciarlo. Hasta entonces, el servicio debe quedarse en tu propia máquina.

## Actividad guiada

Stockhouse 1.0 está en uso, y un cliente escrito el mes pasado no va a cambiar. Clasifica cada cambio como compatible o como ruptura, y da el motivo:

1. `GET /products` también devuelve el campo `unit`.
2. `POST /movements` acepta un campo opcional `note`.
3. Al mes siguiente, `note` pasa a ser obligatorio.
4. `GET /products/{sku}/movements`, que devolvía el historial completo, ahora devuelve solo las últimas 50 líneas.
5. Una salida de un almacén que se está contando recibe un 409 con un `type` nuevo, `/problems/warehouse-closed`.

Después escribe la sección "Compatibilidad" de tu `docs/api.md`, en seis frases como máximo, y di cómo entregarías el cambio 3. Compara con la [respuesta](../answers/README.es.md#contrato-y-compatibilidad).

## Resumen

Prueba cada cambio contra un cliente que nunca se actualizará. Añadir suele ser seguro; quitar, exigir o cambiar un significado, no. Decide la regla antes de que llegue el primer cliente.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un solo formato de error](../one-error-format/README.es.md) · [Siguiente: Revisar el diseño](../reviewing-the-design/README.es.md)
