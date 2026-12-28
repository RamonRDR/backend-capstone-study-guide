# Expiring Reservations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Dar un plazo a las reservas y devolver las existencias una sola vez, incluso con peticiones simultáneas.

**Nivel:** Mid-level · **Tiempo:** 5-8 horas · **Antes:** [Probar peticiones simultáneas](../../modules/m06/testing-simultaneous-requests/README.es.md)

## Contexto

La primera versión dejó una cosa fuera a propósito: "Liberación automática de productos apartados. Revisar si las reservas olvidadas bloquean ventas". Ahora ocurrió. Marina escribe: "El sábado tenía 12 lámparas en el estante y no podía vender ninguna, porque todas estaban apartadas para personas que nunca vinieron. Normalmente vienen en dos días. Después de eso, las lámparas deberían quedar libres solas."

"Solas" es la parte difícil. En cierto segundo algo cambia, y nadie envió una petición. Tú decides **cuándo ocurre el vencimiento** en tu sistema. Y en ese mismo segundo un cliente puede estar en el mostrador con el dinero.

## Requisitos

1. `POST /reservations` acepta un `hours` opcional, un número entero de 1 a 168, y 48 cuando falta. Su respuesta y `GET /reservations/{id}` tienen un campo nuevo, `expires_at`.

2. Cuando `expires_at` pasa, las unidades están disponibles de inmediato: en las listas de productos y de saldos, y para una venta, un traslado y una reserva nueva. No depende de un comando que alguien tenga que ejecutar. El historial no recibe ninguna línea, porque ninguna unidad se movió.

3. Desde ese momento, `GET /reservations/{id}` dice `expired` en `state`. `deliver` y `release` responden 409, `/problems/reservation-closed`, con el mismo `state`, y no cambian nada.

4. Cuando una entrega espera por la fila de la reserva y el plazo pasa mientras tanto, la entrega se rechaza. Lo que cuenta es el momento en que obtiene la fila, no el momento en que empezó a esperar. Del mismo modo, una venta que espera por el saldo recibe las unidades cuyo plazo pasó mientras tanto.

5. Para los informes, `python -m app.expire` escribe `expired` en la columna `state` de las reservas abiertas cuyo plazo pasó y muestra, por ejemplo, `3 reservations expired.` Llama a `stock.expire_reservations(engine)`, que devuelve el número. Cada reserva se cuenta una vez, y una que se está entregando al mismo tiempo nunca se sobrescribe.

6. La migración añade `reservations.expires_at`, nunca vacía. Las reservas abiertas de hoy reciben 48 horas desde el momento de la migración, y una reserva que la versión 1.0 escriba después también recibe 48 horas. Mientras ninguna fila esté `expired`, `downgrade` funciona y conserva todas las reservas.

7. Tus pruebas están en `tests/test_expiry.py`, y ninguna espera a que pase el tiempo. Un registro de decisión en `docs/decisions` compara al menos tres momentos para el vencimiento, con el costo de cada uno.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/expiring-reservations ../expiring-reservations
cd ../expiring-reservations
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA expiry"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dexpiry"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dexpiry"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/expiring-reservations ../expiring-reservations
```

Escribe primero el registro de decisión. Después busca `OPEN` en `app/`: cada lugar que suma lo que está apartado debe cambiar, y olvidar uno da una pantalla y una venta que discrepan. Para que el tiempo pase en una prueba o a mano, cambia la fila:

```bash
python tools/sql.py "UPDATE reservations SET expires_at = now() WHERE id = 1"
```

## Qué ve el verificador

Cambia `expires_at` en las filas y mira todos los lugares donde aparecen o salen unidades. Para las peticiones que se encuentran, él mismo retiene la fila de la reserva o la del saldo, pregunta a PostgreSQL si tu petición está esperando y solo entonces deja pasar el plazo, así que el orden nunca depende de la suerte. También migra datos antiguos, escribe una reserva como la versión 1.0 y vuelve atrás. Al final ejecuta `tests/test_expiry.py` y `tests/test_stock.py`.

No juzga tu registro de decisión, ni si la definición de "apartado" existe en un lugar o en cuatro. No puede decirte si 48 horas es lo correcto para Marina. Usa la rúbrica antes de la [solución](solution/README.es.md).

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Decisión | Solo la opción elegida | Tres opciones, sin sus costos | Tres opciones, qué muestra cada una cuando una tarea se detiene, y cuándo revisarla |
| Una definición | La condición se copió, y una copia es distinta | Se copió igual en todas partes | Tiene un nombre y un lugar |
| Peticiones que se encuentran | No se consideraron | Protegidas, con una prueba que duerme | Protegidas, con una prueba que decide el orden y que viste fallar |
| Entrega | Los clientes antiguos pierden sus unidades el primer día | Nadie pierde unidades, y la vuelta no se estudió | El plan dice hasta cuándo se puede volver y qué cierra el camino |

## Extensiones

1. El cliente llama: "Voy mañana, por favor espera". Añade una operación que prorroga una reserva. ¿Y si llega un segundo tarde?
2. Marina quiere llamar a las personas cuya reserva termina hoy. ¿Qué necesita el servicio, y qué no debería guardar?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Defect from an Issue](../defect-from-an-issue/README.es.md) · [Siguiente: Repeatable CSV Import](../repeatable-csv-import/README.es.md)
