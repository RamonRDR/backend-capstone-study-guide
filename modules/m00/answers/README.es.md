# M00: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Qué es un capstone

1. Lo demuestra, si el pedido original y tu lista están en el repositorio. Pide ver un punto que quedó fuera y el motivo.
2. No lo demuestra. Un servicio en un portátil, con datos inventados, no dice nada sobre ese número. Pide una medición, con la máquina, los datos y las peticiones usadas, o quita la frase.
3. Lo demuestra en parte, como mucho. Commits pequeños, notas claras y respuestas a una revisión muestran buenos hábitos. No muestran meses de trabajo con otras personas.
4. Lo demuestra en parte, hasta que alguien lo intente. Pide a otra persona que siga las instrucciones en una máquina que nunca tuvo el proyecto y anota dónde se detuvo.

Tu frase es buena cuando nombra algo que otra persona puede comprobar, como "sé encontrar y corregir un defecto que describe un usuario".

[Volver a la lección](../what-is-a-capstone/README.es.md)

## Comprobar si estás listo

1. Dos filas. `CABLE` suma 0, así que `HAVING` la quita. Para repasar: [HAVING](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m03/having/README.es.md).

```text
LAMP    6
SWITCH  7
```

2. Empieza por 4. El servidor funciona y entendió la petición; la petición no encaja con el inventario actual. La guía usa 409. Un estado que empieza por 5 le diría al cliente que el servicio está roto y que reintentar puede ayudar. Para repasar: [errores del cliente](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m02/client-errors/README.es.md).

3. El cambio que ya hiciste va contigo a la rama nueva. Para repasar: [crear y cambiar de rama](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/branches/01-create-and-switch/README.es.md).

```bash
git switch -c fix-balance
git add stock.py
git commit -m "fix: refuse a change that leaves the balance below zero"
```

4. El estado 422, porque `abc` no es un número entero. La función ni siquiera se ejecuta. Para repasar: [primera aplicación](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m00/first-application/README.es.md).

5. La regla que omite un cambio que dejaría el total por debajo de cero. Sin el `if`, la prueba sigue pasando. Para repasar: [valores límite](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m02/boundary-values/README.es.md).

```python
def test_balance_skips_a_change_that_would_go_below_zero():
    assert balance([10, -4, -8]) == 6
    assert balance([10, -10]) == 0
```

Con cuatro o cinco respuestas correctas, sigue adelante. Con dos o tres, repasa esos temas y sigue. Con ninguna o una, estudia antes las guías anteriores, porque aquí los temas aparecen juntos.

[Volver a la lección](../readiness-check/README.es.md)

## El cliente y el pedido

Una tabla posible:

| Frase | Hecho | Deseo | Duda |
|---|---|---|---|
| 4 | Los productos cambian de almacén, y durante horas no están en ninguna hoja | Saber dónde está todo en cualquier momento | ¿Quieres ver "en camino", o basta con que salgan de un lado y entren en el otro? |
| 5 | Se apartan productos para clientes | Ninguno dicho | ¿Cuánto tiempo quedan apartados, y quién puede liberarlos? |
| 6 | Hoy los números se corrigen a mano | Limitar quién corrige y saber quién lo hizo | ¿Quiénes son "algunas personas"? ¿Un vendedor puede ver las correcciones? |
| 7 | Ninguno | Una aplicación con gráficos, "sería bonito" | ¿Qué quieres decidir cuando mires los gráficos? |
| 8 | Ninguno | Confiar en el sistema y tenerlo pronto | ¿Qué pasa en la tienda si se detiene una hora? ¿Qué fecha importa, y por qué? |

Las dos marcadas aquí son las de las frases 5 y 4. La respuesta sobre productos apartados decide si la cantidad disponible es distinta de la cantidad en el estante. La respuesta sobre cajas en camino decide si una transferencia es un paso o dos. Ambas cambian las tablas y las reglas. Los gráficos, en cambio, pueden esperar sin cambiar nada más.

[Volver a la lección](../the-client-and-the-request/README.es.md)

## El proyecto Stockhouse

1. `app/database.py`. Si cambia la forma de conectar, solo cambia ese archivo.
2. De la variable de entorno `STOCKHOUSE_DATABASE_URL`, leída en `app/settings.py`. Sin ella, el servicio se niega a iniciar y el error nombra la variable. Nunca muestra el valor, porque el valor contiene una contraseña.
3. Ninguna. El hito 0.1 solo demuestra que el servicio inicia, llega a la base de datos e informa su estado. Eso es útil para el equipo, pero Marina todavía no puede hacer nada con él. Dilo con honestidad cuando lo muestres.

[Volver a la lección](../the-stockhouse-project/README.es.md)

## Preparar el entorno

1. Falla una prueba, la que espera un servicio listo. Las otras ocho pasan: el servicio inicia, está activo y dice que no está listo.

```text
FAILED tests/test_service.py::test_ready_when_the_database_answers
1 failed, 8 passed in 0.17s
```

2. Las tres pruebas que necesitan la dirección real se detienen con un error, antes de empezar. Las otras seis no usan la variable:

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
6 passed, 3 errors in 0.15s
```

La segunda es más fácil, porque el mensaje nombra qué corregir. En la primera, la prueba solo muestra 503 en lugar de 200. El servicio no puede saber si el puerto está mal o si el servidor está detenido, así que debes comprobar la dirección y el servidor. Por eso conviene rechazar una mala configuración al inicio, siempre que el servicio pueda reconocerla.

[Volver a la lección](../preparing-the-environment/README.es.md)

## Ejecutar el primer hito

1. Con la base de datos en ejecución, el verificador no encuentra nada mal. Con ella detenida, encuentra el problema:

```text
problem: GET /ready: expected 503, got 200
Milestone 0.1, database stopped: 1 problem(s).
```

2. La prueba de abajo falla, porque espera 503 y recibe 200. Construye el servicio con una dirección donde nada escucha, así que tu base de datos sigue en ejecución:

```text
FAILED tests/test_service.py::test_alive_but_not_ready_without_the_database
1 failed, 8 passed in 0.17s
```

3. La pregunta cuesta una consulta muy corta y es la razón de ser de `/ready`. Una respuesta que nunca cambia no informa nada. Si el costo llegara a ser un problema, podrías guardar la respuesta unos segundos, después de medir.

[Volver a la lección](../running-the-first-milestone/README.es.md)

## Tu ritmo de trabajo

1. Las diez pruebas pasan. El mensaje empeoró y nadie lo notó: las pruebas solo comprueban que nombra la variable. La parte que ayuda a quien lee a corregir el problema no tiene prueba.

2. La prueba más pequeña es una línea más en la prueba que ya comprueba el mensaje. `PREFIX` también entra en el import del principio del archivo:

```python
from app.settings import DATABASE_URL, PREFIX, Settings, load_settings
```

```python
        load_settings(environment)
    assert PREFIX in str(error.value)
    assert "secret" not in str(error.value)
```

Mientras faltan las palabras, fallan cuatro casos. Con el mensaje de vuelta, todo pasa:

```text
4 failed, 6 passed in 0.19s
10 passed in 0.17s
```

Un buen mensaje para el commit es "test: check that the error shows the expected start". No hace falta una nota, porque no hubo una elección que explicar.

3. Cuatro ciclos, en este orden: corregir la comprobación de salud, porque alguien la espera; renombrar la variable, sola, para que la revisión sea fácil; crear la tabla de productos; actualizar el README en el mismo ciclo que el cambio que describe, o solo si ya estaba mal. La tabla necesita una nota, porque sus claves y columnas son elecciones caras de cambiar después.

[Volver a la lección](../working-rhythm/README.es.md)
