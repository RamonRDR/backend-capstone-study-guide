# Simulacro de entrevista Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** básica · 30 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

Te postulas a un primer empleo de desarrollo backend, en un equipo pequeño que mantiene los sistemas internos de tiendas. La persona que entrevista leyó tu currículum, vio Stockhouse en él y no abrió el código. Quiere oír cómo piensas, así que di en voz alta lo que estás mirando y lo que no sabes.

## Etapa 1: Presenta un servicio que construiste

**6 minutos**

"Háblame de este Stockhouse, en unos tres minutos. Después te haré dos preguntas: ¿qué parte fue la más difícil, y qué no demuestra el proyecto?"

## Etapa 2: Lee una función

**8 minutos**

"Esta función debería decir cuántas unidades, de todos los productos, hay en un almacén. Norte tiene 25 lámparas y 65 cables. Este se registró ayer y nunca recibió nada. No hay ningún almacén con el código WEST. ¿Qué responde la función para `NORTH`, para `EAST` y para `WEST`? ¿Qué cambiarías, y qué pruebas escribirías?"

```python
def warehouse_total(engine: Engine, code: str) -> dict:
    with transaction(engine) as session:
        units = session.scalar(
            select(func.sum(Balance.quantity))
            .join(Warehouse, Warehouse.id == Balance.warehouse_id)
            .where(Warehouse.code == code))
    return {"warehouse": code, "units": units}
```

## Etapa 3: Dos personas vendieron la última unidad

**7 minutos**

"Queda una lámpara. Dos personas presionan el botón en el mismo segundo, y las dos leen 'vendido'. El código lee el saldo, comprueba que sea al menos 1 y escribe el número nuevo, todo en una transacción. ¿Cómo ocurrió esto? ¿Cómo lo evitarías, y qué ve entonces la segunda persona?"

## Etapa 4: Una frase que no está clara

**5 minutos**

"Un cliente escribe: 'Quiero que el sistema nos avise de los productos viejos.' Tienes cinco minutos con él. ¿Qué preguntas, y qué haces después de la llamada?"

## Etapa 5: Viernes, cinco de la tarde

**4 minutos**

"Tienes un cambio pequeño listo para entregar. Una prueba falla, y parece no tener nada que ver con tu cambio. La ejecutas de nuevo, y pasa. Una persona del equipo dice 'envíalo'. ¿Qué haces?"

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/junior/answers/README.es.md)
