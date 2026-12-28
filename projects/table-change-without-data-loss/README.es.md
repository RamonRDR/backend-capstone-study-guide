# Table Change without Data Loss

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Separar una columna en uso en una tabla nueva sin perder datos ni detener la versión anterior.

**Nivel:** Mid-level · **Tiempo:** 6-9 horas · **Antes:** [Probar migraciones](../../modules/m06/testing-migrations/README.es.md), [Volver a una versión anterior](../../modules/m07/going-back/README.es.md)

## Contexto

Marina quiere anotar el día en que un cliente prometió venir. Ese día pertenece al pedido, y Stockhouse no tiene pedidos. Tiene un texto, `reservations.reference`, que cada persona escribe a su manera: `ORDER-7`, `" order-7 "`, `Order-7`. Antes de que exista el día, el pedido necesita un lugar propio.

La tienda no se detiene por esto. La versión 1.0 sigue vendiendo mientras cambias la tabla debajo de ella, y durante unos días las dos versiones pueden estar en ejecución. En [Cambiar una tabla en uso](../../modules/m03/changing-a-table-in-use/README.es.md) diste un nombre nuevo a una columna, con una versión intermedia que escribía las dos. Esta vez no hay versión intermedia: 1.0 no puede cambiarse, y tu versión nueva no conoce la columna antigua. Quien entiende los dos lados tiene que ser la base de datos.

## Requisitos

1. Dos textos son el mismo pedido cuando son iguales sin los espacios de alrededor y en mayúsculas. Un texto que queda sin nada pertenece al pedido `NO-NUMBER`. Cualquier otro texto se conserva, aunque no sea un número.

2. La migración `0005` crea `orders`, con `id` y un `number` único, y añade `reservations.order_id`, que todavía puede quedar vacía. Cada reserva antigua recibe su pedido. Nada de lo que lee la versión 1.0 cambia, ni siquiera un espacio.

3. Después de `0005`, la versión 1.0 todavía inserta, lee y cierra reservas con su propio SQL. La versión nueva ve el pedido correcto en lo que escribe 1.0, y 1.0 encuentra el número en `reference` en lo que escribe la versión nueva.

4. En la API, nada cambia para los clientes. El campo se sigue llamando `reference`, y la versión nueva responde con el número del pedido.

5. Las dos versiones pueden usar el mismo pedido nuevo en el mismo momento. Existe una vez, y nadie recibe un error.

6. La migración `0006` elimina `reservations.reference` y hace obligatoria `order_id`. Si alguna reserva no tiene pedido, o tiene un pedido que no es el de su texto, la migración rechaza, dice cuántas son y deja todo como estaba. El mismo código de la versión nueva funciona antes y después de ella.

7. Cada paso tiene vuelta. De `0006` a `0005`, la versión 1.0 funciona otra vez, con el número del pedido en `reference`. De `0005` a `0004`, cada texto está como se escribió.

8. En `docs/delivery.md`, escribe el plan en orden: qué comando, qué versión está en ejecución, qué demuestra que puedes continuar y hasta cuándo se puede volver.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/table-change-without-data-loss ../table-change-without-data-loss
cd ../table-change-without-data-loss
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA orders"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dorders"
python -m alembic upgrade 0004
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dorders"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/table-change-without-data-loss ../table-change-without-data-loss
```

La carpeta tiene siete reservas inventadas, escritas como escribe la gente, en [strange-reservations.sql](../../practice/m09/table-change-without-data-loss/start/strange-reservations.sql). Cárgalas antes de escribir la primera migración y predice qué pedidos deben existir:

```bash
python tools/sql.py strange-reservations.sql
```

Para que la base de datos traduzca, lee sobre [disparadores en PL/pgSQL](https://www.postgresql.org/docs/17/plpgsql-trigger.html). Solo necesitas uno pequeño, `BEFORE INSERT`, que llena la columna que está vacía.

## Qué ve el verificador

Empieza en `0004` con las siete reservas, sube un paso a la vez y, entre los pasos, hace el papel de la versión 1.0 con el mismo SQL que envía 1.0. Daña dos enlaces y espera que el último paso rechace. Vuelve desde cada paso. Después ejecuta las pruebas de las existencias y las de las migraciones.

No ve tu plan, cuánto tiempo queda cerrada la tabla con tu número real de filas, ni si `0006` puede ejecutarse por accidente el primer día. Eso último es el error más caro de este proyecto. Piénsalo antes de abrir la [solución](solution/README.es.md).

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Dos versiones | La tienda se detiene por el cambio | 1.0 escribe, y la versión nueva lo ve después | Cada versión ve al instante lo que escribe la otra |
| Datos raros | Descubiertos durante la entrega | Limpiados con una regla que nadie escribió | Contados antes, con una regla que Marina aceptó |
| Eliminación | Confía en la copia | Busca enlaces vacíos | Compara cada enlace con el texto, con la tabla cerrada |
| Plan | "Ejecutar las migraciones" | Pasos en orden, sin una prueba entre ellos | Cada paso tiene su prueba, su vuelta y lo que se pierde |

## Extensiones

1. La tabla tiene 80 millones de filas, y un solo `UPDATE` la cerraría mucho tiempo. ¿Cómo cambias `0005`?
2. Ahora añade el día que pidió Marina. ¿Qué operación lo recibe, y qué pasa con `NO-NUMBER`?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Repeatable CSV Import](../repeatable-csv-import/README.es.md) · [Siguiente: Inherited Service Rescue](../inherited-service-rescue/README.es.md)
