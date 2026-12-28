# Revisión con rúbrica

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Recibir una revisión con rúbrica, responder a cada punto y registrar qué vas a cambiar

## Prerrequisitos

[La demostración](../the-demonstration/README.es.md), con tus páginas en `docs` en commits. Si es posible, alguien que mire tu proyecto durante una hora más o menos.

## Conceptos

Pregunta a un amigo "¿qué te parece mi proyecto?" y recibes "¡muy bueno!". La pregunta no permite otra cosa. Una **rúbrica** es una lista de puntos, cada uno con lo que hay que mirar y una escala pequeña, para que la persona mire en lugar de ser amable:

| Puntos | Significado |
|---:|---|
| 0 | No existe |
| 1 | Existe, con huecos que importan |
| 2 | Funciona, y hay prueba |

La otra mitad es tuya. Cada punto recibe una de tres respuestas: **cambió**, con el commit; **cambiará**, con una issue; **no cambiará**, con el motivo. "Gracias" no es una respuesta, y tampoco explicar que la persona no entendió. Si no entendió, una página falló.

No tienes la obligación de aceptarlo todo. Un rechazo con motivo muestra más que diez cambios hechos para agradar.

## Ejemplos

Estas son tres líneas de una revisión de Stockhouse 1.0, el hito al que estás llegando. Quien revisa es inventado. Lo que se vio es real, y puedes repetirlo:

| Punto | Puntos | Lo que se vio |
|---|---:|---|
| Los límites están escritos | 1 | Fingí que Marina olvidó la contraseña. Ningún comando cambia una, `add marina manager` dice que ya existe ese usuario, y ninguna página lo admite |
| El código se puede cambiar | 1 | Busqué dónde entraría un motivo nuevo, "return" (devolución). Si alguien olvida `change_for`, una devolución saca unidades en lugar de reponerlas |
| El acceso está cerrado | 1 | Envié muchos inicios de sesión equivocados, y nada me detuvo |

## Resultados esperados

Quien escribió el proyecto responde:

| Punto | Respuesta |
|---|---|
| Contraseña olvidada | **Cambiará**, issue "Cambiar la contraseña de una persona con un comando". Hasta entonces, entra en la lista de lo que falta |
| Un motivo nuevo | **No cambiará** ahora. La API y la tabla rechazan un motivo desconocido, así que nadie puede registrar una devolución hoy. Quien lo añada empieza por una prueba de `change_for` |
| Intentos sin límite | **Cambiará** antes de que el servicio salga de esta máquina. Ya es el primer punto abierto en `docs/security.md` |

La primera línea es la más valiosa: quien lo escribió había leído el proyecto cien veces y nunca olvidó una contraseña. La tercera no encontró nada nuevo, y eso es una buena noticia sobre la página. Nadie sumó los puntos. Un total esconde cuál de ellos es 0.

## Errores comunes

Responder al instante: lee todo, espera unas horas y solo entonces escribe. Cambiar todo lo que se pidió, también lo que empeora el proyecto. Pedir una revisión de "todo": entrega la rúbrica y una hora. Rellenar la rúbrica por tu cuenta y llamarlo revisión: es útil, pero es una evidencia más débil, así que di quién la rellenó.

## Seguridad

Da a quien revisa el repositorio y los datos de práctica, nunca acceso a un servicio en uso ni a tus secretos. La persona prueba inicios de sesión equivocados solo en su propia copia. Si la revisión encuentra una debilidad en un servicio que la gente ya usa, no va a una página pública antes de la corrección.

## Actividad guiada

1. Antes de tu propia revisión, entrena la respuesta. Estos cuatro comentarios llegaron sobre Stockhouse. Para cada uno, comprueba si es verdad, elige una de las tres respuestas y escríbela:

- "Deberías guardar los tokens en Redis. Todo el mundo lo hace."
- "No encontré ninguna prueba de dos ventas al mismo tiempo, y ese era el punto principal."
- "Provoqué una venta rechazada y miré el log. No dice qué producto era."
- "El puerto 5433 estaba en uso en mi máquina, y perdí diez minutos."

2. Crea `docs/review.md` con una tabla: punto, qué mirar, puntos, qué se vio, tu respuesta. Usa estos ocho puntos y escribe qué mirar en cada uno: el pedido se cumple; las existencias son correctas; el código se puede cambiar; las pruebas lo notan; el acceso está cerrado; inicia desde cero; se puede operar; los límites están escritos.
3. Entrégala a quien va a revisar, recíbela sin defenderte y responde a todas las líneas. Si no hay nadie, espera un día y rellénala como si el proyecto fuera de otra persona. Haz los cambios pequeños, abre una issue para cada "cambiará" y haz un commit de la página.

Compara con la [respuesta](../answers/README.es.md#revisión-con-rúbrica). Para la revisión de un cambio en GitHub, mira [code review](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/08-code-review/README.es.md).

## Resumen

Una rúbrica hace que quien revisa mire, y tres respuestas posibles hacen que decidas: cambió, cambiará, no cambiará. Registra todas, también las incómodas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: La demostración](../the-demonstration/README.es.md) · [Siguiente: Cerrar la versión 1.0.0](../closing-version-one/README.es.md)
