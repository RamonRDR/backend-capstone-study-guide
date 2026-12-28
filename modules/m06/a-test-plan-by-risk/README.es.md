# Un plan de pruebas por riesgo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir el nivel de cada prueba por el riesgo que cubre y por su costo

## Prerrequisitos

[Revisión básica de seguridad](../../m05/basic-security-review/README.es.md), con el hito 0.4 en `my-stockhouse` y todas sus pruebas pasando.

## Conceptos

Las pruebas de Stockhouse llegaron una a una, cada una con su porción. Juntas son 150, y nadie ha preguntado si son las correctas. La cantidad de pruebas dice cuánto se escribió, no qué se detectaría. En este módulo el servicio no cambia. La suite sí.

Empieza por lo que le costaría más a Marina y haz dos preguntas sobre cada riesgo. ¿Dónde debe estar una prueba, como mínimo, para ver ese defecto? ¿Y cuánto cuesta ese lugar?

| Nivel | Qué puede ver | Qué no puede ver |
|---|---|---|
| La regla sola | Una decisión equivocada, con los números recibidos | Si los números eran correctos |
| A través de la API, con PostgreSQL | El camino completo de una petición | Dos peticiones que se encuentran |
| Peticiones simultáneas | Un bloqueo que falta | Qué línea está mal |
| Migraciones con datos | Filas que cambian o desaparecen | El comportamiento del servicio |

Elige el nivel más barato que puede ver el defecto. Uno más caro también lo ve, pero es más lento y dice menos sobre la causa.

## Ejemplos

Primero, mide el precio de dos niveles en tu propia suite:

```bash
python -m pytest -q
python -m pytest -q tests/test_rules.py
python -m pytest -q tests/test_stock.py --durations=6
```

Después crea `docs/testing.md` con el primer riesgo de tu `docs/plan.md`:

```markdown
# Test plan

| Risk | Level of the test | File |
|---|---|---|
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | `test_stock.py` |
```

Este riesgo necesita el nivel caro. La regla recibe 25 y decide bien, y una petición sola también funciona. El defecto solo existe entre dos peticiones, así que ninguna prueba más barata puede verlo.

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker, abreviado:

```text
150 passed in 25.01s

19 passed in 0.02s

0.52s call     tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
0.32s call     tests/test_stock.py::test_twenty_sellers_and_five_units
0.20s setup    tests/test_stock.py::test_a_sale_leaves_one_line_in_the_history
36 passed in 8.90s
```

Tus tiempos y cantidades pueden ser otros. Mira la proporción: 19 casos de las reglas cuestan casi nada, y cada prueba con la base de datos paga unos 0,2 s de `setup` antes de empezar. En una ejecución completa aquí, las preparaciones sumaron 16 s y las pruebas en sí, 9 s. [Probar con PostgreSQL](../testing-with-postgresql/README.es.md) reduce esa parte.

## Errores comunes

Probar todo a través de la API porque "es lo real": la suite se vuelve lenta y la gente deja de ejecutarla. Probar todo aislado porque es rápido: cada pieza está bien, y falta el bloqueo. Escribir el plan a partir de la lista de archivos: `settings.py` recibe tanta atención como el inventario. Leer la cobertura como una nota: una línea que se ejecutó no es un resultado que se comprobó.

## Seguridad

Tu suite crea y borra un esquema, `stockhouse_tests`, en la base de datos de la variable `STOCKHOUSE_DATABASE_URL`. Nunca toca tus datos de ejemplo. Aun así, no ejecutes pruebas con la dirección de una base de datos que usan otras personas.

## Actividad guiada

1. Añade estos riesgos a la tabla, en el orden de lo que le costarían a Marina. Para cada uno, elige el nivel más barato que lo ve y busca en `tests/` el archivo que lo hace hoy. Escribe "nadie" cuando no haya ninguno.

- Una regla acepta lo que debería rechazar.
- Una migración pierde o cambia filas antiguas.
- Un programa que usa la API deja de funcionar después de un cambio.
- Una operación queda abierta, o un rol puede hacer demasiado.
- Una lista repite o pierde líneas.

2. Escribe una sección "What it does not test" con tres puntos, cada uno con su motivo.

Compara con la [respuesta](../answers/README.es.md#un-plan-de-pruebas-por-riesgo). Para la idea en general, mira [una estrategia de pruebas por riesgo](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.es.md).

## Resumen

Enumera los riesgos por su costo, da a cada uno la prueba más barata que puede verlo y escribe lo que queda fuera. Los huecos de la tabla son el trabajo de este módulo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Probar las reglas](../testing-the-rules/README.es.md)
