# Un solo formato de error

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Definir errores con los que un cliente pueda actuar sin leer el texto del mensaje

## Prerrequisitos

[Recursos y operaciones](../resources-and-operations/README.es.md), con tu `docs/api.md`, y el servicio de 0.1 listo para ejecutarse.

## Conceptos

El estado 409 dice que la petición no encaja con el estado actual. No dice por qué. La pantalla de quien vende necesita saber más: ¿faltan unidades o la reserva ya se cerró? En el primer caso puede ofrecer las unidades que quedan. En el segundo, debe leer la reserva de nuevo.

Un error tiene dos lectores. Un programa necesita un valor que nunca cambia. Una persona necesita una frase que ayude. Si solo existe la frase, el programa empieza a buscar palabras en ella y se rompe el día en que alguien mejora el texto.

No necesitas inventar un formato. La [RFC 9457](https://datatracker.ietf.org/doc/html/rfc9457) define uno para HTTP, con el tipo de medio `application/problem+json`:

| Campo | Para quién | Qué dice |
|---|---|---|
| `type` | Programa | Qué problema es. Es una URI, y el cliente decide por ella |
| `status` | Programa | El mismo número que el estado HTTP |
| `title` | Persona | Un nombre corto, el mismo cada vez que ocurre este problema |
| `detail` | Persona | Qué ocurrió esta vez |
| Campos adicionales | Programa | Los datos para el siguiente paso, como `available` |

La RFC dice que los clientes no deberían extraer datos de `detail` y que deben ignorar los campos adicionales que no conocen. El costo de un solo formato es que también debes llevar a él los errores que el framework crea solo. Hay una discusión más larga en la lección opcional [diseñar errores consistentes](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/error-design/README.es.md).

## Ejemplos

Primero, mira qué dice tu servicio hoy. Inícialo y, en otra terminal, pide una dirección que no existe y después usa un método equivocado. En PowerShell, escribe `curl.exe`:

```bash
curl -i http://127.0.0.1:8000/products
curl -i -X POST http://127.0.0.1:8000/health
```

Ahora el plan para el tercer ejemplo de `docs/acceptance.md`: el Norte tiene 25 lámparas, y alguien intenta retirar 26.

```json
{
  "type": "/problems/not-enough-units",
  "title": "Not enough units",
  "status": 409,
  "detail": "25 units of LAMP-E27 are available in NORTH.",
  "available": 25
}
```

## Resultados esperados

Las respuestas de 0.1, abreviadas al estado, el tipo del contenido y el cuerpo:

```text
HTTP/1.1 404 Not Found
content-type: application/json
{"detail":"Not Found"}

HTTP/1.1 405 Method Not Allowed
content-type: application/json
{"detail":"Method Not Allowed"}
```

Esto se ejecutó en Linux con PostgreSQL 17 en Docker. FastAPI escribió esos cuerpos, y en ellos no hay `type`. Si mañana `GET /products/LAMP-E99` también respondiera "Not Found" así, un cliente no podría distinguir una dirección equivocada de un producto que no existe. El error planeado se puede usar sin leer ninguna frase: el programa compara `type`, lee `available` y ofrece 25.

## Errores comunes

Un `type` distinto para cada producto: este nombra la clase de problema, y el producto va en `detail`. Un `type` llamado `error` para todo: el cliente vuelve a leer texto. Un `status` en el cuerpo distinto del real: nadie sabe a cuál creer. Cincuenta tipos el primer día: crea uno cuando el cliente vaya a hacer algo distinto.

## Seguridad

El `detail` va al otro lado de la red. Explica cómo corregir la petición y nunca lleva SQL, una ruta de archivo ni el texto de una excepción. Eso pertenece al log del servicio.

## Actividad guiada

Añade una sección "Errores" a tu `docs/api.md`. Para cada situación, decide el `type`, el estado y qué puede hacer el cliente. Di si necesita un campo adicional:

1. Alguien pide los saldos de `LAMP-E99`, que no existe.
2. Alguien retira -5 unidades.
3. Alguien entrega una reserva que otra persona liberó hace un minuto.

Después evalúa dos cambios: Marina pide un `title` más amable, y una persona del equipo quiere renombrar `available` a `left`. ¿Cuál rompe un cliente escrito correctamente? Compara con la [respuesta](../answers/README.es.md#un-solo-formato-de-error).

## Resumen

`type` y los campos adicionales son para el programa y no cambian. `title` y `detail` son para las personas y pueden mejorar. Todo rechazo usa el mismo formato.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Recursos y operaciones](../resources-and-operations/README.es.md) · [Siguiente: Contrato y compatibilidad](../contract-and-compatibility/README.es.md)
