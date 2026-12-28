# Comprobar si estás listo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comprobar tu punto de partida con tareas cortas y elegir qué repasar antes

## Prerrequisitos

[Qué es un capstone](../what-is-a-capstone/README.es.md). No hace falta instalar nada: lee y responde en papel.

## Conceptos

Esta guía une Python, SQL, HTTP, Git, FastAPI y pruebas automatizadas. No los enseña otra vez desde el principio. No necesitas dominarlos. Necesitas lo suficiente para leer un ejemplo corto y encontrar lo que no recuerdas.

La pregunta "¿sé SQL?" no tiene una respuesta útil. Una tarea corta sí: o tu respuesta coincide, o no. Así que mide con tareas y repasa solo lo que falló. Repasar todo antes es una forma cómoda de no empezar nunca.

## Ejemplos

Esta es una tarea del mismo tamaño que las de la actividad. ¿Qué muestra?

```python
def balance(changes):
    total = 0
    for change in changes:
        if total + change < 0:
            continue
        total += change
    return total


print(balance([10, -4, -8, 5]))
```

## Resultados esperados

```text
11
```

Después de 10 y -4, el total es 6. El cambio de -8 lo dejaría en -2, así que se omite, y 5 lleva a 11. Si escribiste 3, sumaste todo y no viste el `continue`. Eso es un error de lectura, no una falta en tu Python. Ambos cuentan, pero solo la falta necesita un repaso.

## Errores comunes

Mirar la respuesta antes de escribir la tuya: leer una solución da la sensación de saberla. Tratar un fallo como prueba de que no estás listo: solo te dice qué lección abrir. Saltarte la lista porque terminaste un curso: lleva pocos minutos y no cuesta nada.

## Seguridad

Las tareas usan datos inventados y no ejecutan nada. Cuando repases con un ejemplo de otro sitio, léelo antes de ejecutarlo, sobre todo si borra archivos o tablas.

## Actividad guiada

Escribe cada respuesta antes de abrir la solución.

1. SQL. La tabla `movements` tiene las filas de abajo. ¿Qué filas devuelve la consulta?

```text
sku     change
LAMP        10
LAMP        -4
CABLE        3
CABLE       -3
SWITCH       7
```

```sql
SELECT sku, SUM(change) AS quantity
FROM movements
GROUP BY sku
HAVING SUM(change) > 0
ORDER BY sku;
```

2. HTTP. Un cliente pide retirar 50 unidades y solo hay 12. ¿El estado debe empezar por 2, 4 o 5? ¿Por qué?

3. Git. Estás en `main` y cambiaste el archivo `stock.py`. Escribe los comandos que registran ese cambio en una rama nueva llamada `fix-balance`.

4. FastAPI. ¿Qué recibe la petición `GET /products/LAMP?limit=abc`?

```python
@app.get("/products/{sku}")
def product(sku: str, limit: int = 10) -> dict[str, object]:
    return {"sku": sku, "limit": limit}
```

5. Pruebas. La única prueba de la función `balance`, del ejemplo, está abajo. ¿Qué regla de la función puede romperse sin que falle ninguna prueba? Escribe la prueba que falta.

```python
def test_balance_adds_the_changes():
    assert balance([10, -4]) == 6
```

Compara con la [respuesta](../answers/README.es.md#comprobar-si-estás-listo), que también dice qué repasar.

## Resumen

Mide con tareas cortas en lugar de una sensación. Repasa solo lo que falló y empieza: el propio proyecto mostrará el resto.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Qué es un capstone](../what-is-a-capstone/README.es.md) · [Siguiente: El cliente y el pedido](../the-client-and-the-request/README.es.md)
