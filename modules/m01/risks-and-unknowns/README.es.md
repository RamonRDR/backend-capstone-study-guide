# Riesgos e incertidumbres

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ordenar los riesgos del proyecto y reducir el mayor con un experimento pequeño

## Prerrequisitos

[Alcance y lo que queda fuera](../scope-and-non-goals/README.es.md). Para el experimento, la base de datos de M00 en ejecución, el entorno activo y la dirección definida en `STOCKHOUSE_DATABASE_URL`.

## Conceptos

Un plan es una lista de cosas en las que crees. Algunas son falsas, y las caras son las que descubres en la última semana. Un **riesgo** es algo que puede pasar y que te costaría caro. Dale dos palabras, alta, media o baja: una para la **probabilidad** y otra para la **pérdida**. Pon primero los que tienen ambas altas.

Las palabras son una suposición, y está bien: sirven para elegir qué hacer primero. Después, cada riesgo necesita una respuesta: algo que harás, y cuándo. "Tener cuidado" no es una respuesta.

A veces la mejor respuesta es un **experimento**: un programa pequeño que responde una pregunta y después se desecha. Escribe la pregunta antes de ejecutarlo, y qué cambiaría en el plan cada resultado. Un experimento que no puede cambiar el plan es solo diversión.

## Ejemplos

El mayor riesgo de este proyecto ya ocurrió una vez: dos vendedores, un número. Pero eso fue con hojas de cálculo. La pregunta es: ¿también pasa con PostgreSQL, si el código lee el saldo y después escribe el nuevo? Si no, R3 es simple. Si pasa, el plan necesita una prueba y una decisión antes de que algo dependa de ello.

El script [oversell.py](../../../practice/m01/risks-and-unknowns/oversell.py) está **mal a propósito**, así que no copies su código en tu servicio. Crea una tabla con 5 unidades e inicia 20 vendedores. Cada uno hace esto:

```python
    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
    time.sleep(pause)  # the seller talks to the customer
    if seen < 1:
        return False
    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
    return True
```

Antes de seguir, escribe cuántas ventas esperas. Después, en `my-stockhouse`, ejecútalo. El comando es el mismo en PowerShell:

```bash
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
```

## Resultados esperados

Esto se ejecutó en Linux, con PostgreSQL 17 en Docker:

```text
units before:          5
sellers at once:       20
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

El riesgo es real. Quince unidades se vendieron y no existen, y no apareció ningún error. El saldo es aún peor: dice 4, como si hubiera ocurrido una venta, porque los vendedores leyeron 5 y cada uno escribió 4 encima del otro. PostgreSQL hizo exactamente lo que se le pidió. El defecto está en el intervalo entre leer y escribir.

El experimento no dice cómo resolverlo. Eso es tema de M04. Lo que cambia hoy es el plan: ahora tiene una prueba que escribir, Q1, y una decisión que tomar.

## Errores comunes

Enumerar treinta riesgos: nadie los lee, así que quédate con los cuatro o cinco que cambiarían lo que haces. "La base de datos puede detenerse" sin una respuesta: di qué hace la tienda durante esa hora. Convertir el experimento en producto: no tiene pruebas y se escribió para fallar. Confiar en una ejecución que no muestra el problema: los defectos simultáneos dependen del momento.

## Seguridad

El script crea solo la tabla `oversell_experiment` y borra solo esa tabla: al final, y también al principio, por si una ejecución interrumpida la dejó. Ejecútalo solo en la base de datos de práctica. Nunca hagas un experimento así en una base de datos que alguien usa.

## Actividad guiada

1. Predice las tres últimas líneas para cada opción, y solo después ejecútala: `--sellers 1`, `--sellers 5` y `--pause 0`. ¿Qué resultado es el más peligroso para Marina, y por qué?
2. Crea `docs/plan.md` con una tabla de riesgos: riesgo, probabilidad, pérdida y respuesta. Usa los dos vendedores y tres más: el saldo puede no coincidir con su historial, el primer conteo lo escriben personas, y Marina todavía no ha visto nada. Ponlos en orden.
3. Añade un riesgo de tu propio proyecto que no sea de código, con su respuesta.

Compara con la [respuesta](../answers/README.es.md#riesgos-e-incertidumbres).

## Resumen

Ordena los riesgos por probabilidad y pérdida, y da una acción a cada uno. Para el mayor, un experimento pequeño hoy es más barato que una sorpresa en la última semana.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Alcance y lo que queda fuera](../scope-and-non-goals/README.es.md) · [Siguiente: Porciones verticales](../vertical-slices/README.es.md)
