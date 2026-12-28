# Simulacro de entrevista Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** avanzada · 60 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

La empresa construye servicios pequeños para clientes que no tienen equipo técnico. Tú liderarías el backend de dos de ellos, con una persona Junior y una Mid-level. A quien entrevista le importa tu orden: qué miras primero, qué dejas fuera y cómo lo explicas a alguien que no programa. Di tus suposiciones en voz alta.

## Etapa 1: Diseña un servicio pequeño a partir de un pedido

**18 minutos**

"Clave Norte es una escuela de música ficticia. Quien la dirige escribe: 'Tenemos ocho salas y treinta profesores. Reservan salas en un calendario compartido, y dos veces este mes dos profesores llegaron a la misma sala a la misma hora. A veces alguien no viene y la sala queda vacía. Queremos algo simple, y quizá los alumnos podrían verlo algún día.' Llévame de este mensaje a un diseño que un equipo pueda empezar. Pregunta lo que necesites, y yo respondo."

## Etapa 2: Una entrega que salió mal después de una migración

**15 minutos**

"La versión 1.1 trae una regla nueva: un pedido solo puede tener una reserva abierta. La migración se ejecutó primero y funcionó, y después las copias del servicio se reemplazaron una por una. A las 10:05, con una copia de 1.1 y dos de 1.0 en uso, las personas que venden empiezan a quejarse. `GET /ready` responde `ready` en todas. Tienes la migración y un fallo de una copia de 1.0. Una persona te cuenta: 'el cliente quiere lámparas y cables, y solo entran las lámparas.' ¿Qué ocurrió, qué haces en los próximos diez minutos, y qué haces mañana? En la versión 1.1, el `INSERT` nombra este índice en su `ON CONFLICT`."

```text
# migrations/versions/0005_one_reservation_for_each_order.py
op.create_index("reservations_one_open_by_order", "reservations", ["reference"],
                unique=True, postgresql_where=sa.text("state = 'open'"))

# the log of a copy of 1.0
{"level": "error", "event": "defect", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

## Etapa 3: La lista lenta

**9 minutos**

"Un cliente dice que la lista de productos tarda cuatro segundos los sábados. Los demás días es rápida. Una persona del equipo propone una caché, y otra propone un servidor más grande. Tienes una tarde. ¿Qué haces?"

## Etapa 4: Un cambio grande y una fecha cercana

**8 minutos**

"La persona Junior de tu equipo abre un cambio con 1.400 líneas, el miércoles. Se debe entregar el viernes. En diez minutos encuentras dos cosas: la regla principal no tiene prueba de dos peticiones juntas, y la mitad de las líneas renombra archivos. La persona se esforzó mucho y está nerviosa. ¿Qué haces y dices?"

## Etapa 5: Abrir el servicio hacia afuera

**10 minutos**

"Marina llama: 'Desde el lunes, las personas que venden usarán Stockhouse en casa, en sus propios teléfonos.' Hoy es jueves, y el servicio responde solo dentro de la tienda, por HTTP. ¿Qué debe ser cierto antes del lunes, qué puede esperar, y qué le dices si no todo alcanza?"

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/senior/answers/README.es.md)
