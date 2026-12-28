# Criterios de aceptación

[English](acceptance-criteria.md) · [Português](acceptance-criteria.pt-BR.md) · [Español](acceptance-criteria.es.md)

Un elemento marcado tiene evidencia en el repositorio; los demás dependen de GitHub.

## Sprint 1

- [x] AC-01.01 · Documentos de fundación y diez ADR en tres idiomas
- [x] AC-01.02 · Manifiesto con 12 módulos y 96 entradas planificadas, ID estables, objetivos y prerrequisitos
- [x] AC-01.03 · El esquema y el validador rechazan todos los casos negativos
- [x] AC-01.04 · Mapa de superposición contrastado con las guías publicadas
- [x] AC-01.05 · Stockhouse 0.1 supera sus pruebas, inicia, pierde la base de datos y se recupera, con PostgreSQL en Docker y sin Docker
- [x] AC-01.06 · Toda action está fijada por el SHA completo del commit
- [x] AC-01.07 · Repositorio público, licencia MIT y configuración aprobada, verificados por lectura
- [x] AC-01.08 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-01.09 · Cuatro checks obligatorios en modo estricto, verificados por lectura
- [x] AC-01.10 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-01.11 · Squash autorizado y verificación de main después del merge

## Sprint 2

- [x] AC-02.01 · Siete lecciones de M00 en tres idiomas, con el mismo código, respuestas y navegación
- [x] AC-02.02 · Toda salida mostrada se observó en Linux, y cada límite de la verificación está escrito en la lección o en la auditoría
- [x] AC-02.03 · El verificador acepta Stockhouse 0.1 y rechaza los ocho defectos plantados, cada uno por el motivo esperado, con la base de datos en ejecución y detenida
- [x] AC-02.04 · La misma demostración pasa en Ubuntu y Windows
- [x] AC-02.05 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-02.06 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-02.07 · Squash autorizado y verificación de main después del merge

## Sprint 3

- [x] AC-03.01 · Veinticuatro lecciones de M01, M02 y M03 en tres idiomas, con el mismo código, respuestas y navegación
- [x] AC-03.02 · Toda salida mostrada se observó en Linux, y cada límite de la verificación está escrito en la lección o en la auditoría
- [x] AC-03.03 · Stockhouse 0.2 migra una base de datos vacía, carga los datos de ejemplo dos veces sin duplicados y pasa sus pruebas
- [x] AC-03.04 · El verificador rechaza los defectos plantados de 0.1 y 0.2, cada uno por el motivo esperado, en cada estado de la base de datos
- [x] AC-03.05 · El experimento de M01 muestra la venta sin existencias en CI y no deja ninguna tabla
- [x] AC-03.06 · La misma demostración pasa en Ubuntu y Windows
- [x] AC-03.07 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-03.08 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-03.09 · Squash autorizado y verificación de main después del merge

## Sprint 4

- [x] AC-04.01 · Veintidós lecciones de M04, M05 y M06 en tres idiomas, con el mismo código, respuestas y navegación
- [x] AC-04.02 · Toda salida mostrada se observó en Linux, y cada límite de la verificación está escrito en la lección o en la auditoría
- [x] AC-04.03 · Las peticiones simultáneas nunca venden unidades que no existen, y una petición repetida con la misma clave cambia las existencias una vez
- [x] AC-04.04 · Toda operación fuera de la lista pública rechaza una petición sin token, y solo los gerentes corrigen las existencias
- [x] AC-04.05 · El verificador rechaza los defectos plantados de 0.3, 0.4 y 0.5, cada uno por el motivo esperado
- [x] AC-04.06 · La suite de Stockhouse 0.5 detecta sus doce defectos plantados
- [x] AC-04.07 · La misma demostración pasa en Ubuntu y Windows
- [x] AC-04.08 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-04.09 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-04.10 · Squash autorizado y verificación de main después del merge

## Sprint 5

- [x] AC-05.01 · Quince lecciones de M07 y M08 en tres idiomas, con el mismo código, respuestas y navegación
- [x] AC-05.02 · Doce categorías de referencia con 100 registros, cada uno con sintaxis, ejemplo, cuidado, lección y página oficial, comprobados por una prueba
- [x] AC-05.03 · Toda salida mostrada se observó en Linux, y cada límite de la verificación está escrito en la lección o en la auditoría
- [x] AC-05.04 · Una copia limpia de 0.6 y de 1.0 se inicia con un comando, sin root y solo con lo que el servicio necesita en la imagen
- [x] AC-05.05 · La misma imagen rechaza la contraseña pública y las personas de ejemplo con la configuración de la tienda
- [x] AC-05.06 · Toda respuesta de 1.0 tiene un número elegido por el servicio, y el log no tiene contraseña, token ni nombre
- [x] AC-05.07 · Las suites detectan sus 14 y 16 defectos plantados, y el verificador rechaza los 8 de 0.6 y 1.0
- [x] AC-05.08 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-05.09 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-05.10 · Squash autorizado y verificación de main después del merge

## Sprint 6

- [x] AC-06.01 · Ocho proyectos con soluciones en los tres idiomas: tres Junior, tres Mid-level y dos Senior
- [x] AC-06.02 · 36 quizzes, 12 desafíos, 24 preguntas y tres simulacros de entrevista de 30, 45 y 60 minutos, cada uno con su respuesta
- [x] AC-06.03 · Las pruebas fijas aceptan la respuesta de cada proyecto y desafío, y rechazan el inicio y todo defecto plantado
- [x] AC-06.04 · En el proyecto solo con documentos, el verificador busca partes abiertas, y la página dice que el resto necesita una persona y la rúbrica
- [x] AC-06.05 · Las páginas de las evaluaciones son iguales a sus datos, y 15 quizzes se demuestran ejecutándolos
- [x] AC-06.06 · Las pruebas fallan cuando falta una cantidad, un idioma, una respuesta o un enlace a una lección
- [x] AC-06.07 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-06.08 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-06.09 · Squash autorizado y verificación de main después del merge

## Sprint 7

- [x] AC-07.01 · Las lecciones, las respuestas y la referencia se leyeron completas en portugués, los proyectos y las evaluaciones se leyeron en inglés, y las demás páginas se leyeron por muestra
- [x] AC-07.02 · Los tres idiomas tienen el mismo código, los mismos títulos, listas y tablas en todas las páginas publicadas, y cada diferencia restante se revisó
- [x] AC-07.03 · El contrato, el lock externo y las rutas congeladas están definidos, y la página de handoff existe en los tres idiomas
- [x] AC-07.04 · El consumidor de referencia rechaza versiones flotantes, enlaces, submódulos, rutas inseguras, archivos cambiados, ausentes o de más, y contenido inválido
- [x] AC-07.05 · El consumidor no ejecuta nada del snapshot, y la vuelta al snapshot anterior está probada
- [x] AC-07.06 · El workflow de release de los hitos 0.6 y 1.0 inicia y comprueba la imagen exacta que publica
- [x] AC-07.07 · CI aprobado en Ubuntu y Windows, con logs leídos
- [x] AC-07.08 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-07.09 · Squash autorizado y verificación de main después del merge

## Sprint 8

- [x] AC-08.01 · Símbolo y color elegidos por el mantenedor en una lámina de opciones, antes del arte final
- [x] AC-08.02 · Misma geometría y diseño de las otras guías, con 22 archivos en SVG y PNG
- [x] AC-08.03 · Archivos SVG sin scripts, direcciones externas ni texto vivo, con el origen y el SHA-256 de cada archivo registrados
- [x] AC-08.04 · Los números de la tarjeta comparados con el currículo por la CI
- [x] AC-08.05 · README en tres idiomas con banner, badges de idioma y de las guías, badges técnicos, prerrequisitos y la tabla de los módulos
- [x] AC-08.06 · La página del currículo completo lista cada entrada una vez y en orden, en tres idiomas, y la CI la compara con el manifiesto
- [x] AC-08.07 · Arte final y README aprobados por el mantenedor
- [x] AC-08.08 · CI pasa en Ubuntu y Windows, con logs leídos
- [x] AC-08.09 · Codex Review y auditoría separada en el HEAD exacto
- [x] AC-08.10 · Squash autorizado y verificación de main después del merge

## Sprint 9

- [x] AC-09.01 · Notas de la versión en tres idiomas, con los números comparados con el currículo por la CI
- [x] AC-09.02 · Versión y enlace a las notas en el README, y changelog cerrado para la 1.0.0
- [x] AC-09.03 · Descripción, sitio, licencia y temas del repositorio revisados
- [x] AC-09.04 · Ningún cambio en las lecciones, los proyectos, la referencia y las evaluaciones
- [ ] AC-09.05 · CI pasa en Ubuntu y Windows, con logs leídos
- [ ] AC-09.06 · Codex Review y auditoría separada en el HEAD exacto
- [ ] AC-09.07 · Squash autorizado y verificación de main después del merge
- [ ] AC-09.08 · Imagen de vista previa subida en la configuración por el mantenedor
- [ ] AC-09.09 · Tag y release autorizados, y verificados después de la publicación
