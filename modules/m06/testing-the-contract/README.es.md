# Probar el contrato

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Detectar un cambio que rompe la API antes que un cliente

## Prerrequisitos

[Probar con PostgreSQL](../testing-with-postgresql/README.es.md), con la suite nueva pasando y todo en commits. Esta lección no necesita base de datos.

## Conceptos

Alguien de Lumen escribe un pequeño programa para la caja, y lee el campo `balance` de cada venta. Al mes siguiente renombras ese campo, cambias tus pruebas con él, y todo pasa. El programa de la caja se detiene. Tus pruebas no lo protegieron, porque cambiaron junto con el código.

Falta una copia de la promesa que no siga al código por sí sola. FastAPI ya escribe el contrato. Si lo guardas en un archivo del repositorio, `contract.json`, dos preguntas se pueden responder sin iniciar nada:

- **¿El código cumple la promesa?** Algo que un cliente usa hoy desapareció, cambió de tipo o ahora exige más. Eso es un cambio que rompe.
- **¿La promesa está al día?** Se añadió algo. Nadie se rompe, pero el archivo debe decirlo.

El costo es un paso más en cada cambio de la API, y esa es la idea. Una promesa nueva se convierte en una decisión que aparece en la revisión, y no en un accidente.

## Ejemplos

Trae la herramienta del hito, guarda la promesa de hoy y compara:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/contract.py tools/
python tools/contract.py save
python tools/contract.py
```

Lee la función `breaking_changes` de la herramienta: recorre el contrato anterior y busca cada parte en el nuevo. Después crea `tests/test_contract.py`, con una prueba para cada pregunta:

```python
"""The promise in contract.json against the code of today. No database is needed."""
import json

import pytest

from tools.contract import PROMISED, breaking_changes, current


@pytest.fixture(scope="module")
def promised():
    return json.loads(PROMISED.read_text(encoding="utf-8"))


def test_the_code_keeps_the_promise(promised):
    assert breaking_changes(promised, current()) == []


def test_the_promise_is_up_to_date(promised):
    """A compatible change also needs a new promise: python tools/contract.py save"""
    assert current() == promised
```

Haz el commit de `contract.json`, de la herramienta y de las pruebas. Ahora haz dos cambios equivocados, uno a la vez, y ejecuta la herramienta y las pruebas después de cada uno. En `app/schemas.py`, `expires_in` de `LoggedIn` pasa a ser `str` en lugar de `int`. En `app/routes.py`, la ruta de transferencias pierde el 409 y pasa a decir `refusals(404, 422)`.

## Resultados esperados

Las dos respuestas de la herramienta, ejecutada en Linux:

```text
POST /login 200: the type of expires_in changed
1 breaking change(s).

POST /transfers: the status 409 is gone
1 breaking change(s).
```

Las dos pruebas fallan cada vez, en 0,1 s. El segundo cambio es sutil: el servicio todavía responde 409, y solo el contrato lo olvidó. Quien escriba un cliente nuevo a partir del contrato no se preparará para un rechazo que llegará.

La misma herramienta también cuenta una historia real. Al comparar los contratos de los hitos 0.3 y 0.4, encontró 22 cambios que rompen: 11 operaciones que ahora piden inicio de sesión y 11 límites nuevos. Eran correctos y se hicieron a propósito antes de 1.0. La herramienta no los prohíbe. Hace que los digas en voz alta.

## Errores comunes

Ejecutar `save` porque una prueba está en rojo: eso borra la promesa que la prueba protegía, así que ejecuta antes la comparación y léela. Guardar en el pipeline, automáticamente: la promesa vuelve a seguir al código, y nadie decide. Comparar solo el texto de los dos archivos: un campo opcional nuevo y uno eliminado parecen igual de graves.

## Seguridad

`contract.json` va al repositorio, así que léelo una vez: los ejemplos y las descripciones solo deben tener datos inventados, y ninguna dirección o nombre de una máquina real. Muestra qué operaciones existen, algo que `/openapi.json` ya hace.

## Actividad guiada

Deshaz los dos cambios. Para cada uno de los nuevos de abajo, predice qué dice la herramienta y cuál de las dos pruebas falla. Después pruébalo y deshazlo.

1. `MOST = 100_000` en `app/schemas.py`.
2. Una línea nueva en `NewTransfer`: `note: Name | None = None`.
3. Un cuarto estado, `"expired"`, en la lista de `Reservation`.
4. La descripción de `expires_in` pasa a ser `"In minutes."`, y el servicio enviará minutos.

¿Cuáles de los cuatro aceptarías con un `save`, y qué harías con los otros? Compara con la [respuesta](../answers/README.es.md#probar-el-contrato).

## Resumen

Conserva la promesa en un archivo que solo cambia cuando alguien decide. Una herramienta encuentra lo que desapareció o exige más, y una persona todavía lee la diferencia, porque una herramienta no entiende el significado.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar con PostgreSQL](../testing-with-postgresql/README.es.md) · [Siguiente: Probar peticiones simultáneas](../testing-simultaneous-requests/README.es.md)
