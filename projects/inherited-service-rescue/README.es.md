# Inherited Service Rescue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Asumir un servicio con defectos, ordenar el trabajo por riesgo y entregarlo estable.

**Nivel:** Senior · **Tiempo:** 9-14 horas · **Antes:** [Revisión básica de seguridad](../../modules/m05/basic-security-review/README.es.md), [Cerrar la versión 1.0.0](../../modules/m08/closing-version-one/README.es.md)

## Contexto

Otro equipo trabajó en Stockhouse después de la versión 1.0 y se fue. Añadió devoluciones, una lista de personas y una búsqueda por nombre. Nadie puede responder preguntas sobre eso, y Marina perdió la paciencia: "Las existencias de bombillas crecieron después de dos devoluciones, y nadie compró ninguna. Ana registró una devolución, y las unidades nunca entraron. La lista de devoluciones es más lenta cada semana. La búsqueda falla con las bombillas O'Neill. Y ayer la versión nueva se detuvo a mitad de la instalación, pero en la computadora del equipo funcionaba."

Esas son las quejas. Hay al menos diez defectos, y el peor no está en la lista, porque nadie lo notó. La suite pasa entera. Tu trabajo es descubrir qué está mal, decidir el orden y entregar una versión en la que Marina pueda confiar, sin escribir todo de nuevo.

## Requisitos

Primero viene el plan, y después el comportamiento que debe tener el servicio:

1. Completa `RESCUE.md` antes de cambiar cualquier código. Cada defecto tiene un lugar en el orden, quién pierde con él, si el daño puede deshacerse y la evidencia que viste. Ningún `TODO` queda en el archivo.

2. `POST /returns` recibe `sale`, `quantity`, `reason` (`damaged` o `unwanted`) y una `note` opcional. Cualquier persona que inició sesión puede usarla. La respuesta es 201 con `recorded` (siempre `true`), `id`, `sale`, `quantity` y `balance`, y el movimiento tiene el motivo `return`.

3. Todas las devoluciones de una venta juntas nunca superan lo que se vendió, también cuando dos llegan a la vez. El rechazo es 409, `/problems/not-enough-units`, con `available`. Una venta que no existe es 404, `/problems/not-found`. Un movimiento que no es una venta, o una cantidad menor que 1, es 422, `/problems/invalid-request`.

4. Una devolución que falla a la mitad no deja nada atrás, y su respuesta es un error.

5. `GET /returns` responde con `items` (`id`, `sale`, `sku`, `quantity`, `reason`, `note`) y `next`, con la más nueva primero, y recibe `after` y `limit`, de 1 a 100. El número de consultas no crece con la página.

6. `GET /people` es solo para gerentes; cualquier otra persona recibe 403, `/problems/not-allowed`. Cada elemento tiene `username`, `role` y `active`, y nada más, en el orden de `username`.

7. `GET /products/search?name=` busca el texto exactamente como se escribió, en cualquier parte del nombre. Las mayúsculas no hacen diferencia, y ningún carácter es especial.

8. En la tienda, ningún error cuenta al cliente lo que pasó por dentro, ni siquiera con `STOCKHOUSE_DEBUG=1`. La `note` de un cliente nunca llega al log.

9. Las migraciones funcionan en una tienda que ya tiene devoluciones. Las antiguas reciben el motivo `not-recorded`.

10. Tus pruebas están en `tests/test_returns.py` y `tests/test_people.py`, y fallan con el código del equipo anterior.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/inherited-service-rescue ../inherited-service-rescue
cd ../inherited-service-rescue
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA rescue"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Drescue"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Drescue"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/inherited-service-rescue ../inherited-service-rescue
```

El equipo anterior también cambió siete archivos de `app/`. Compara la carpeta con `stockhouse/1.0` antes de leer cualquier otra cosa, porque la diferencia es toda la herencia. Después usa cada operación nueva dos veces: una bien y otra como lo haría una persona cansada. Esta es la instalación que se detuvo, a pequeña escala:

```bash
python call.py ana POST /returns sale=2 quantity=1 reason=unwanted
python -m alembic downgrade 0005
python -m alembic upgrade head
```

## Qué ve el verificador

Prueba cada comportamiento de arriba: devoluciones en partes, dos a la vez con el orden decidido por la prueba, un fallo en la segunda mitad, una búsqueda con caracteres especiales, un error con la configuración de la tienda y la migración con una fila en la tabla. Después ejecuta tus pruebas y vuelve a poner el `app/returns.py` antiguo para ver si lo notan.

De `RESCUE.md` solo ve que no quedó ningún `TODO`. El orden, los motivos y lo que haces hoy, antes de cualquier corrección, son la mitad de este proyecto, y solo la rúbrica los juzga. Pide a otra persona que lea el plan y ataque el orden.

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Orden | El orden de las quejas o de los archivos | Por gravedad, sin decir quién pierde | Por el daño, por lo que no puede deshacerse y por lo que bloquea el resto |
| Evidencia | "El código parece mal" | Algunos defectos se vieron ocurrir | Cada defecto tiene una petición, una consulta o una línea que lo muestra |
| Hoy | Espera las correcciones | Cierra algo, sin decir qué hace la tienda mientras tanto | Detiene el daño en minutos, y la tienda sabe cómo trabajar hasta la entrega |
| Contención | Todo se escribió de nuevo | Correcciones mezcladas con cambios de gusto | Cambios pequeños, y una lista de lo que queda con el motivo |
| Datos antiguos | Nadie los menciona | Dice que puede haber filas equivocadas | Tiene una consulta para los candidatos y una persona que decide |

## Extensiones

1. Marina pregunta: "¿Nos robaron las contraseñas?" Escribe la respuesta en cinco frases que entienda, sin prometer lo que no puedes saber.
2. El equipo anterior tenía una suite que pasaba. ¿Qué tres reglas de revisión habrían detenido la mayoría de estos defectos?
3. Volvió una bombilla dañada, y hoy regresa a las unidades que se pueden vender. ¿Es un defecto? ¿De quién es esa decisión?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Table Change without Data Loss](../table-change-without-data-loss/README.es.md) · [Siguiente: Your Own Service](../your-own-service/README.es.md)
