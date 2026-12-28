# Probar las reglas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Probar las reglas de negocio sin servidor ni base de datos

## Prerrequisitos

[Un plan de pruebas por riesgo](../a-test-plan-by-risk/README.es.md), con todo en commits. PostgreSQL solo hace falta una vez, para ejecutar la suite completa.

## Conceptos

Las reglas del inventario reciben números y responden con un número o un rechazo. Por eso M04 las probó con una tabla de casos, sin servidor ni base de datos. Una tabla tiene una debilidad: solo contiene las situaciones que alguien imaginó.

En este nivel hay otro camino. Los números que importan son pequeños, y cada llamada tarda menos de una millonésima de segundo, así que una prueba puede intentar **todos** los casos pequeños. Necesita una frase que sea verdadera para todos, y la frase no debe copiar el código. El código dice "lo que sale debe estar disponible". La prueba dice el mismo hecho desde el otro lado: "lo que se queda debe cubrir las unidades apartadas".

El precio es la lectura. Una tabla de ejemplos se le puede mostrar a Marina, y un bucle no. Así que el bucle encuentra, y la tabla explica.

## Ejemplos

Alguien quiere "simplificar" la regla. En `balance_after`, en `app/rules.py`, haz este cambio equivocado a propósito:

```python
    available = balance - reserved or balance
```

Ejecuta la suite completa. Después crea `tests/test_lab.py`, un archivo solo para esta lección:

```python
from app import rules


def test_every_small_case():
    """What stays must cover the units set aside. Nothing else is refused."""
    for balance in range(31):
        for reserved in range(balance + 1):
            for change in range(-35, 36):
                fits = balance + change >= reserved
                try:
                    after = rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
                except rules.NotEnoughUnits as refusal:
                    assert not fits and refusal.extra == {"available": balance - reserved}
                else:
                    assert fits and after == balance + change
```

```bash
python -m pytest -q tests/test_rules.py tests/test_lab.py -l
```

## Resultados esperados

La suite de 150 pruebas acepta el defecto. El bucle no lo acepta, y `-l` muestra los valores que lo rompieron. Ejecutado en Linux con PostgreSQL 17 en Docker, abreviado:

```text
balance    = 1
change     = -35
reserved   = 1
FAILED tests/test_lab.py::test_every_small_case - AssertionError: assert (not...
1 failed, 19 passed in 0.05s
```

Con la regla correcta, el bucle prueba 35 216 casos en 0,02 s. A través de la API, una venta tardó unos 0,05 s aquí, así que los mismos casos necesitarían casi media hora, por cálculo y sin contar la preparación.

## Errores comunes

Copiar la fórmula del código en la prueba: las dos se equivocan juntas, y la prueba pasa. Números aleatorios sin anotar cuáles: la prueba falla hoy, pasa mañana, y nadie sabe qué caso era. Un mock de la base de datos para probar una regla: si la regla lo necesita, está en el lugar equivocado. Comprobar solo que algo se rechazó: el rechazo también lleva un número, y quien vende lo lee.

## Seguridad

Estás rompiendo el código real a propósito. Haz un commit antes de cada experimento, un cambio a la vez, y termina con `git status`: `app/rules.py` no debe aparecer en la lista.

## Actividad guiada

1. Explica el defecto con las palabras de Marina: ¿qué se puede vender ahora? ¿Por qué ningún caso de `test_rules.py` lo vio?
2. Añade una línea a los casos de `test_the_refusal_says_how_many_are_available`, con números que Marina entendería, y mira cómo falla. Después repara la regla y mira cómo pasa. Conserva ese caso.
3. Prueba estos dos cambios, uno a la vez, y antes de cada ejecución predice cuántas pruebas lo notan. En el rechazo, cambia `available=available` por `available=balance`. En el `if`, borra `change < 0 and`. Uno de ellos no lo nota nadie. ¿Falta una prueba?
4. Decide si `test_lab.py` se queda en el proyecto y escribe el motivo.

Compara con la [respuesta](../answers/README.es.md#probar-las-reglas).

## Resumen

Una regla que solo depende de sus argumentos se puede probar con todos los casos pequeños. Enuncia el hecho de otra manera que el código y convierte cada sorpresa en un ejemplo que una persona puede leer.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un plan de pruebas por riesgo](../a-test-plan-by-risk/README.es.md) · [Siguiente: Probar con PostgreSQL](../testing-with-postgresql/README.es.md)
