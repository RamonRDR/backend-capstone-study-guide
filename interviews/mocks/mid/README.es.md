# Simulacro de entrevista Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** intermedia · 45 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

El equipo de cuatro personas mantiene un servicio de stock como Stockhouse, en uso en varias tiendas. Busca a alguien que lleve una funcionalidad de la conversación con el cliente hasta la entrega, con poca ayuda. Puedes asumir que conoces el código de Stockhouse 1.0. Quien entrevista interrumpe y pregunta "¿por qué?" con frecuencia.

## Etapa 1: Una decisión y su precio

**6 minutos**

"Elige una decisión técnica de tu proyecto con la que alguien podría estar en desacuerdo. ¿Qué opciones tenías, por qué elegiste esta, y qué te haría cambiarla?"

## Etapa 2: Una funcionalidad en medio de la entrega

**9 minutos**

"Faltan dos semanas para una fecha prometida. Estás en medio de las transferencias entre tiendas. El cliente llama: 'También necesito ver cuánto vendió cada persona este mes. Es pequeño, ¿no? Lo necesito el mismo día.' Representa esta conversación, y después dime qué haces."

## Etapa 3: Revisa un cambio

**12 minutos**

"Marina dijo: 'Ana tecleó una venta de 10 en lugar de 1, y tuvimos que llamarlos. Dejen que la persona la deshaga.' Una persona del equipo envía esta ruta para Stockhouse 1.0, con una prueba que vende 10 lámparas, deshace la venta y encuentra 25 otra vez. Tómate tres minutos para leerla. Después dame tu revisión, con el punto más grave primero."

```diff
+@private.post("/movements/{id}/undo")
+def undo(number: Number, database: Database) -> dict:
+    with transaction(database) as session:
+        found = session.get(Movement, number)
+        session.execute(update(Balance)
+                        .filter_by(product_id=found.product_id, warehouse_id=found.warehouse_id)
+                        .values(quantity=Balance.quantity - found.change))
+        session.execute(delete(Movement).where(Movement.id == number))
+    return {"undone": number}
```

## Etapa 4: Demuéstralo con una prueba

**8 minutos**

"La persona del equipo corrigió todo. Ahora deshacer añade un movimiento opuesto, con una columna única `undoes`. ¿Cómo demuestras que dos peticiones para deshacer la misma venta, que llegan juntas, devuelven las unidades una sola vez? La prueba debe dar el mismo resultado mil veces."

## Etapa 5: Una queja con un número

**10 minutos**

"Una persona que vende envía una foto de la pantalla: 'El servicio falló', petición `116fbee15c12c906`. Estas son las líneas del log con ese número. La misma persona reserva otros productos sin problema. ¿Cómo vas de aquí al arreglo? Dime los pasos en orden, y qué le respondes hoy."

```json
{"level": "error", "event": "defect", "request": "116fbee15c12c906", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "request": "116fbee15c12c906", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/mid/answers/README.es.md)
