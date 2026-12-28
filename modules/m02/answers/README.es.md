# M02: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Nombrar el dominio

1. Esta es una buena página, y las próximas lecciones usan sus nombres. Si elegiste otros, cámbialos ahora, porque hoy es el día más barato para hacerlo:

| Nombre | Significado | No usar |
|---|---|---|
| `product` | Un tipo de cosa que Lumen vende (producto). Su `sku` nunca cambia | `item`, `article` |
| `warehouse` | Un lugar con su propio conteo (almacén). Su `code` nunca cambia | `store`, `depot` |
| `movement` | Un cambio de un saldo (movimiento): positivo cuando entran unidades, negativo cuando salen | `transaction`, `operation` |
| `reason` | Por qué ocurrió el movimiento (motivo): `purchase`, `sale` o `correction` | `type`, `kind` |
| `reservation` | Unidades apartadas para un cliente (reserva). Siguen en el saldo y no están disponibles | `hold`, `order` |

2. Las correcciones:

- **a.** Dos palabras para una idea. Usa `warehouse` en ambos.
- **b.** Una palabra para dos ideas. La columna es el saldo, 25, y el error muestra lo que todavía se puede vender, 5. Los nombres son `balances.quantity` y `available`.
- **c.** Está bien: la misma palabra en los dos lugares.
- **d.** Una palabra para dos ideas: el código de Lumen y el código del proveedor. El `sku` nunca cambia. Si algún día hace falta el código del proveedor, recibe su propio nombre.

Una buena página tiene una frase para cada nombre que Marina podría confirmar, ningún par de filas con el mismo significado, los nombres rechazados y nada que ningún requisito use. La versión de la guía, en inglés, está en [domain.md](../../../stockhouse/0.2/docs/domain.md).

[Volver a la lección](../naming-the-domain/README.es.md)

## Capas y dependencias

1. Lo nota: `settings.py` falla, con `app.database` en la lista.
2. Lo nota. `ast.walk` recorre el archivo entero, también dentro de las funciones, así que esconder un import no sirve.
3. No lo nota, y las 13 pruebas pasan. En `from app import database`, el módulo es `app`, y `database` es solo el nombre importado. La función registra el primero e ignora el segundo. La reparación es una línea más, después de `found.add(node.module)`:

```python
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
```

Ahora el tercer cambio falla, y tu código real pasa:

```text
E       AssertionError: assert ['app.database'] == []
1 failed, 12 passed in 0.19s
13 passed in 0.19s
```

Conserva esa línea. En M03 añadirás un archivo y su regla a la lista, y el resto de la prueba queda como está.

La última pregunta: no. La ruta usaría la base de datos sin importar nada, así que la prueba pasa y la regla se rompe en su intención. Una comprobación de imports encuentra el accidente común, no todos los casos. El resto queda para quien revisa el cambio. Un buen mensaje de commit es "test: check the direction of the imports".

[Volver a la lección](../layers-and-dependencies/README.es.md)

## Elegir entre alternativas

Una buena comparación:

| Requisito | A. Restar de inmediato | B. Registrar una reserva |
|---|---|---|
| R2, unidades en cada almacén | Dice 5, y quien cuenta el estante encuentra 25 | Dice 25, como en el estante |
| R3, nunca bajo cero | Sencillo: comparar con un número | La venta también debe mirar las reservas abiertas |
| R5, liberar o entregar | Otra cosa debe recordar que esas 20 están esperando | La reserva lo recuerda |
| R7, explicar con el historial | Muestra -20 y +20 de lámparas que nunca se movieron | Muestra solo lo que de verdad entró o salió |
| Costo de cambiar después | Alto: hay que averiguar qué líneas antiguas eran reservas | Bajo: las reservas ya están separadas |

La guía elige B, y tu `docs/domain.md` ya lo dice: las unidades reservadas siguen en el saldo y no están disponibles. Lo que dificulta: cada salida debe recordar las reservas. Si una lo olvida, vende lámparas que estaban prometidas. Recuérdalo en la última lección del módulo.

Tu respuesta es buena si cada celda dice un hecho sobre Stockhouse y no solo "bueno" o "malo", si A recibió la ventaja real que tiene en R3 y si escribiste el precio de tu elección. Elegir A con estos hechos en la página es posible. Elegirla sin la fila de R7, no.

[Volver a la lección](../choosing-between-options/README.es.md)

## Registros de decisiones

1. Un ejemplo del contenido, que la guía tiene en inglés en la [0002](../../../stockhouse/0.2/docs/decisions/0002-balance-beside-its-history.md):

- **Contexto:** R2 pide el saldo en cada venta, R7 pide su explicación, y Q1 necesita algo que una transacción pueda bloquear.
- **Alternativas:** solo el saldo, rápido y sin explicación; solo el historial, que no puede contradecirse, pero es más lento de leer cada mes y no tiene fila que bloquear; los dos, cambiados en la misma transacción.
- **Decisión:** los dos. El historial es la verdad, y el saldo es su suma, ya lista.
- **Consecuencias:** los dos pueden no coincidir, así que una consulta lo busca. Nadie edita un movimiento: un error recibe uno nuevo, con el motivo `correction`.

Tu página es buena si alguien que no estuvo allí puede decir qué rechazaste y por qué, si cita requisitos por su número, si nombra al menos una consecuencia mala y si cabe en una o dos pantallas.

2. Cuatro lugares cambian, en el mismo pull request o commit:

- Una página nueva 0009, con el contexto nuevo: tres personas y 700 líneas. Dice que reemplaza a la 0001.
- En la página 0001, solo el estado: reemplazada por la 0009. Sus motivos se quedan, porque eran correctos para ese día.
- El índice recibe una línea más.
- `tests/test_layers.py` recibe la regla nueva. Una prueba que sigue comprobando la decisión antigua fallaría o, peor, no comprobaría nada.

[Volver a la lección](../decision-records/README.es.md)

## Recursos y operaciones

Las operaciones de la guía, además de `/health` y `/ready`, que ya existen:

| Operación | Éxito | Rechazos |
|---|---|---|
| `GET /products` | 200 | |
| `GET /products/{sku}/balances` | 200 | 404 |
| `GET /products/{sku}/movements` | 200 | 404 |
| `POST /movements` | 201 | 404, 409, 422 |
| `POST /transfers` | 201 | 404, 409, 422 |
| `POST /reservations` | 201 | 404, 409, 422 |
| `POST /reservations/{id}/release` | 200 | 404, 409 |
| `POST /reservations/{id}/deliver` | 200 | 404, 409 |

Las elecciones detrás de la tabla:

- Un producto sin unidades en ningún almacén es un 200 sin nada que sumar. Un código que no existe es un 404. Son hechos distintos.
- La transferencia es una sola operación. Si el cliente enviara dos movimientos y perdiera la red después del primero, 10 lámparas desaparecerían, y R4 dice que cambian los dos lados o ninguno.
- Liberar y entregar son acciones con nombre, porque una reserva puede terminar de dos formas. `DELETE` no diría cuál, y el registro debe quedarse. El 409 es para una reserva que ya se cerró.
- La corrección no necesita una operación nueva. Es un movimiento con el motivo `correction`, y M05 limita quién puede enviarlo.

Tu tabla es buena si cada requisito de R2 a R7 apunta a una operación, si toda operación viene de un requisito y si ningún cliente tiene que calcular un saldo.

[Volver a la lección](../resources-and-operations/README.es.md)

## Un solo formato de error

Con el error del ejemplo, la guía tiene cuatro tipos:

| Caso | `type` | Estado | Qué puede hacer el cliente |
|---|---|---:|---|
| 1 | `/problems/not-found` | 404 | Revisar el código |
| 2 | `/problems/invalid-request` | 422 | Corregir los campos listados en `errors` |
| 3 | `/problems/reservation-closed` | 409 | Leer la reserva de nuevo |
| Ejemplo | `/problems/not-enough-units` | 409 | Ofrecer la cantidad de `available` |

El caso 2 necesita un campo adicional, `errors`, con el nombre de cada campo equivocado, porque un formulario debe marcar la casilla correcta. Los casos 1 y 3 no lo necesitan: el cliente ya sabe qué código envió. El ejemplo y el caso 3 comparten el estado 409 y piden pasos distintos, y por eso el estado solo no basta.

El `title` más amable no rompe a nadie que siguió el contrato, si tu página dice que los textos pueden cambiar. Escribe esa frase allí. Renombrar `available` rompe a todo cliente que lo lee, aunque una persona entienda las dos palabras.

Tu sección es buena si un programa puede elegir su siguiente paso en cada caso sin leer una frase. Los tipos de la guía empiezan con `/`, y eso está permitido. La RFC recomienda una dirección completa cuando sea posible, y no hace falta que abra una página.

[Volver a la lección](../one-error-format/README.es.md)

## Contrato y compatibilidad

1. Compatible. El cliente antiguo ignora el campo.
2. Compatible. El cliente antiguo no lo envía, y eso sigue siendo válido.
3. Ruptura. La misma petición que ayer funcionaba ahora recibe 422.
4. Ruptura, y difícil de ver: el formato es idéntico y el estado es 200, pero un cliente que suma las líneas obtiene un saldo equivocado. Por eso una lista que va a crecer necesita su límite desde la primera versión.
5. Depende de lo que decía el contrato. El estado 409 ya estaba anunciado para esta operación. Si la página pide tratar un `type` desconocido por su estado, es compatible. Si la página dice que la lista de tipos está completa, es una ruptura.

Una buena sección: "Las operaciones nuevas, los campos opcionales nuevos y los campos nuevos en una respuesta son compatibles. Los clientes ignoran lo que no conocen y tratan un `type` desconocido por su estado. Quitar, renombrar, exigir o dar otro significado rompe el contrato. Antes de 1.0, una ruptura recibe una línea en el changelog. Después de 1.0, va a `/v2`, junto a la dirección antigua."

Para el cambio 3, primero pregunta si de verdad debe ser obligatorio. A menudo el servidor puede aceptar que falte la nota y registrar que falta, lo que no rompe a nadie. Si debe serlo, el campo obligatorio va solo a `/v2`, y la dirección antigua continúa sin él durante un plazo que anuncias.

[Volver a la lección](../contract-and-compatibility/README.es.md)

## Revisar el diseño

1. El recorrido, con los pasos como estaban escritos:

| Ejemplo | Resultado de los pasos | ¿Como se esperaba? |
|---|---|---|
| Retirar 10 de 25 | 201, saldo 15, una línea de -10 | Sí |
| Retirar 25 de 25 | 201, saldo 0, porque 25 no es mayor que 25 | Sí |
| Retirar 26 de 25 | 409, disponible 25, nada cambia | Sí |
| Retirar 10 de 25, con 20 apartadas | 201, saldo 15, y hay 20 unidades prometidas | No: debe rechazarse, con 5 disponibles |
| Retirar 0 o -5 | 422, nada cambia | Sí |
| 20 vendedores, 5 lámparas | Uno a la vez por el bloqueo: 5 aceptadas, 15 rechazadas, saldo 0 | Sí |

2. El cuarto. El paso 4 compara con el saldo, y debe comparar con lo que está disponible. La respuesta estaba en `docs/domain.md`: las unidades apartadas siguen en el saldo y no están disponibles. Tres ejemplos pasaron antes que él, así que una revisión que se detiene en los primeros aciertos no encuentra nada. Los pasos corregidos:

```text
3. Lock the row of the balance and read it. Add up the open reservations of
   this product in this warehouse. Available is the balance minus that sum.
4. If the quantity is greater than what is available: 409, not-enough-units,
   with that number in the field "available".
```

3. Debe bloquear la misma fila del saldo antes de comprobar lo que está disponible. Así uno de los dos espera y ve el resultado del otro. Si la venta va primero, quedan 15, y apartar 20 se rechaza. Si la reserva va primero, hay 5 disponibles, y la venta se rechaza. Sin el mismo bloqueo, los dos leen 25 y los dos pasan, que es otra vez el problema de Marina con otro nombre. M04 muestra cómo escribir el bloqueo y lo demuestra con una prueba.

Tu revisión es buena si cada ejemplo tiene un estado de antes y de después con números, si todo hueco se convirtió en una frase escrita o en una pregunta abierta con un plazo, y si otra persona podría repetir el recorrido solo con tus páginas.

[Volver a la lección](../reviewing-the-design/README.es.md)
