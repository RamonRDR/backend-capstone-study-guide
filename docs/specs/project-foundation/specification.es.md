# Especificación

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Meta: v1.0.0, ID de la guía `backend-capstone-study-guide`, pública bajo la licencia MIT. Al terminar la guía, el estudiante ha llevado un servicio de inventario desde el pedido de un cliente hasta la versión 1.0.0 y puede demostrarlo, corregirlo y defender sus decisiones.

## Alcance

- **Incluido:** requisitos, criterios de aceptación, decisiones de arquitectura, contrato de la API, PostgreSQL, migraciones, reglas de inventario, concurrencia, autenticación, pruebas, contenedor, pipeline, documentación, diagnóstico, demostración y revisión con rúbrica.
- **No incluido:** frontend, microservicios, colas, Redis, nube, Kubernetes, macOS y servicios de pago. La seguridad avanzada pertenece a una etapa posterior de la ruta.

## Prerrequisitos

- **Necesario:** Python, Git, terminal, SQL, HTTP, una primera API con FastAPI y pruebas automatizadas, en nivel básico.
- **Recomendado antes de M07:** nociones de contenedores y de GitHub Actions.
- **Herramientas:** Python 3.12, Git y PostgreSQL 17, en un contenedor o instalado directamente. Docker solo es necesario en las lecciones de contenedores de M07. Cada lección también se puede leer sin instalar nada.
- **Coste:** ninguno.

## Metas por seniority

Son metas de estudio, sin promesa de empleo ni certificación.

- **Junior:** entrega una porción completa con su prueba, corrige un defecto a partir de una issue y presenta el servicio.
- **Mid-level:** protege el saldo frente a peticiones simultáneas, cambia la base de datos sin perder datos y mantiene el pipeline.
- **Senior:** justifica las decisiones y lo que quedó fuera, evalúa riesgos y recupera un servicio heredado.

## Hitos

Cada hito funciona por sí solo. Consulta la [ADR-0005](../../adr/0005-stockhouse-project.es.md).

| Hito | Después de | Qué funciona ya |
|---|---|---|
| 0.1 | M02 | La API dice si está activa y lista. El estudiante escribe el plan, las decisiones y el contrato; hay un ejemplo en `docs` de 0.2 |
| 0.2 | M03 | Base de datos creada por una migración, con datos iniciales |
| 0.3 | M04 | Entradas, salidas, transferencias y reservas |
| 0.4 | M05 | Inicio de sesión, roles y registro de quién hizo qué |
| 0.5 | M06 | Suite de pruebas completa, con base de datos real |
| 0.6 | M07 | Un comando inicia todo; el pipeline prueba y empaqueta |
| 1.0 | M08 | Defectos corregidos, documentación y demostración |

## Currículo planificado

| ID | Módulo | Entradas |
|---|---|---:|
| M00 | Primeros pasos | 7 |
| M01 | Del pedido al plan | 8 |
| M02 | Arquitectura y contrato | 8 |
| M03 | Datos y migraciones | 8 |
| M04 | Reglas y flujos | 8 |
| M05 | Acceso y seguridad básica | 7 |
| M06 | Pruebas del servicio | 7 |
| M07 | Contenedor y pipeline | 8 |
| M08 | Operación y entrega | 7 |
| M09 | Proyectos prácticos | 8 |
| M10 | Referencia del capstone | 12 |
| M11 | Práctica y entrevistas técnicas | 8 |

Total: 96 entradas planificadas (68 lecciones, 8 proyectos, 12 categorías de referencia, 8 capítulos de evaluación). El [manifiesto](../../../curriculum/manifest.json) indica cuáles están publicadas.

## Proyectos

- Junior: Supplier Registry. Añadir proveedores a Stockhouse, de la tabla a la ruta probada.
- Junior: Low Stock Report. Responder qué productos hay que comprar, con una consulta y un informe comprobados a mano.
- Junior: Defect from an Issue. Corregir un defecto a partir solo de la issue de un usuario y dejar una prueba de regresión.
- Mid-level: Expiring Reservations. Dar un plazo a las reservas y devolver las existencias una sola vez, incluso con peticiones simultáneas.
- Mid-level: Repeatable CSV Import. Importar un archivo CSV que se pueda enviar de nuevo, con un informe de las líneas rechazadas.
- Mid-level: Table Change without Data Loss. Separar una columna en uso en una tabla nueva sin perder datos ni detener la versión anterior.
- Senior: Inherited Service Rescue. Asumir un servicio con defectos, ordenar el trabajo por riesgo y entregarlo estable.
- Senior: Your Own Service. Llevar un servicio de tu elección del pedido a una demostración revisada con rúbrica.

Perfil Standard: 36 quizzes (12/12/12), 12 desafíos (4/4/4), 24 preguntas técnicas (8/8/8), 8 proyectos (3/3/2) y 3 simulacros de entrevista (1/1/1; 30/45/60 minutos), en el orden Junior/Mid-level/Senior. Son 75 registros de evaluación más 8 proyectos. Los idiomas no multiplican los recuentos, y la dificultad se registra por separado de la seniority recomendada.
