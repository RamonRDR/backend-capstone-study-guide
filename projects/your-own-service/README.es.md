# Your Own Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Llevar un servicio de tu elección del pedido a una demostración revisada con rúbrica.

**Nivel:** Senior · **Tiempo:** 20-40 horas · **Antes:** [Cerrar la versión 1.0.0](../../modules/m08/closing-version-one/README.es.md)

## Contexto

Stockhouse tenía una clienta, un plan y una guía a tu lado. Esta vez nadie te dice qué construir. Eliges un servicio pequeño, para una persona que existe o podría existir, y lo llevas desde el primer pedido hasta una demostración que otra persona revisa.

Este es el proyecto para mostrar en una entrevista. Lo que lo hace bueno no es su tamaño. Es que cada parte puede explicarse: por qué existe, cómo sabes que funciona y qué dejaste fuera.

## Requisitos

Elige el tema primero. Uno bueno pasa estas cuatro preguntas:

- **¿Hay una regla que dos personas a la vez pueden romper?** Sin ella, el servicio es solo un formulario sobre una tabla.
- **¿Puedes decirlo en una frase a alguien que no programa?** Si necesitas tres, es demasiado grande.
- **¿Cabe en tres o cuatro tablas?** Deja el resto para una segunda versión.
- **¿Puede vivir solo con datos inventados?** Evita la salud, el dinero de personas reales y los niños.

No puede ser de existencias ni el servicio de la solución. Algunas ideas: la cola de un taller de reparaciones, las herramientas que los vecinos se prestan, los asientos de un teatro pequeño, los turnos de un grupo de voluntarios. Después entrega:

1. Los ocho documentos de la carpeta, en el idioma que prefieras. Cada `TODO` dice qué va en su lugar.
2. El servicio, en un repositorio propio, con las tablas creadas por migraciones y la regla principal protegida por la base de datos.
3. Pruebas con una base de datos real, una de ellas con dos peticiones a la vez en un orden que la prueba decide.
4. Inicio de sesión y al menos una operación que no todos pueden usar.
5. Un `README.md` con el que otra persona lo inicia sin preguntarte nada.
6. Una copia de los datos que se restauró, y no solo se hizo.
7. Una demostración de diez minutos a una persona y una revisión con la rúbrica de abajo.

## Inicio

En una terminal con el entorno de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/your-own-service ../your-own-service
cd ../your-own-service
git init
git add -A
git commit -m "docs: start the project"
```

La carpeta solo tiene documentos, numerados en el orden del trabajo. Empieza por [el pedido](../../practice/m09/your-own-service/start/1-request.md) y detente ahí hasta tener respuestas de una persona. Si inventas al cliente, pide a alguien que haga ese papel y cambie de idea una vez.

Pon el código en la misma carpeta y haz un commit de cada parte cuando funcione. Escribe cada documento en su momento: un diseño escrito después del código solo describe el código. Cuando quieras ver qué falta, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/your-own-service ../your-own-service
```

## Qué ve el verificador

Muy poco: que los ocho documentos existen y que no quedó ningún `TODO` en ellos. No abre tu código, no ejecuta tus pruebas y no distingue una decisión buena de una mala. Cero problemas quiere decir que los documentos están completos, y nada más.

El resto corresponde a las personas. Entrega la rúbrica a alguien que no te vio trabajar, deja que inicie el servicio sin ayuda y guarda silencio los primeros diez minutos. Lee la [solución](solution/README.es.md) después de escribir tus requisitos, para que no elija por ti.

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Pedido | Empieza por la tecnología | Los deseos se copiaron como requisitos | El problema está claro, y algunos deseos quedaron fuera con un motivo |
| La regla | Solo en una frase | En el código, y dos personas a la vez la rompen | En la base de datos, con una prueba de dos a la vez |
| Prueba | "En mi máquina funciona" | Pruebas que nadie vio fallar | Cada prueba importante se vio fallar, y la salida real está en el documento |
| Entrega | Solo funciona donde se escribió | Inicia en otro lugar, y nadie restauró una copia | Otra persona lo inició sin ayuda, y se restauró una copia |
| Honestidad | No hay límites escritos | Una lista de límites, sin motivos | Qué falta, por qué, y qué cambiaría tus decisiones |

## Extensiones

1. La persona que lo pidió ahora quiere algo que rompe una de tus decisiones. ¿Qué documento cambia primero?
2. Presenta el servicio en dos minutos, sin pantalla, a alguien que programa. ¿Qué dices, y qué esperas que te pregunten?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Inherited Service Rescue](../inherited-service-rescue/README.es.md)
