# Auditoría

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Verificado localmente el 28/12/2026 en Linux:

- El validador de la fundación, el validador del currículo y las pruebas unitarias pasan, solo con la biblioteca estándar.
- Stockhouse 0.1 supera sus pruebas con PostgreSQL 17 en Docker y con PostgreSQL 16 instalado directamente. En ambos inicia, informa su versión, sigue activo cuando la base de datos se detiene y vuelve a estar listo cuando la base de datos regresa.
- Todo enlace del mapa de superposición lleva a un archivo que existe en la release publicada, en los tres idiomas.

Repositorio verificado por lectura el 28/12/2026: público, MIT, `main` en `2c64c2e`. El ruleset `main protection` (30489965) está activo y exige los cuatro checks en modo estricto.

Este registro no verifica: los runners de GitHub ni Codex Review. Su evidencia queda en el PR.

## Sprint 2

El Sprint 1 se cerró el 28/12/2026: el PR 2 entró por squash como `9b39642`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux, con Python 3.13 y PostgreSQL 17 en Docker:

- Los comandos de M00 se ejecutaron en una carpeta separada, como hace un estudiante, y las salidas mostradas vienen de ellos.
- El verificador acepta Stockhouse 0.1 con la base de datos en ejecución y detenida, y rechaza los ocho defectos plantados, cada uno con los problemas exactos esperados. Cuatro de ellos pasan mientras la base de datos está en ejecución, y la lección sobre `/ready` muestra por qué importan los dos estados.
- Los enlaces a otras guías llevan a releases publicadas, en los tres idiomas.

No verificado: la instalación de Python, Docker y PostgreSQL, que se leyó en la documentación oficial. Los comandos PowerShell que copian archivos y manejan la variable se ejecutaron con PowerShell 7 en Linux, no en Windows; el script de activación y `curl.exe` no se ejecutaron.

## Sprint 3

El Sprint 2 se cerró el 28/12/2026: el PR 3 entró por squash como `85e3943`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux, con Python 3.13 y PostgreSQL 17 en Docker:

- Los comandos de M02 y M03 que tocan el servicio se ejecutaron en carpetas separadas, como hace un estudiante, y las salidas mostradas vienen de ellos. El camino de M03 termina en Stockhouse 0.2, con 32 pruebas y ningún problema en el verificador.
- Stockhouse 0.2 migra una base de datos vacía, carga los datos de ejemplo dos veces y pasa sus pruebas. El verificador rechaza sus seis defectos plantados con la base de datos en ejecución, vacía y detenida.
- El experimento de M01 vende 20 unidades cuando hay 5. CI lo repite y comprueba que su tabla ya no existe.
- Con esta configuración, `alembic check` no ve que falta una restricción `CHECK`. La lección lo dice, y una prueba intenta romper cada regla.

No verificado: las lecciones en Windows, los caminos de M01 a M03 sin Docker y las pantallas de GitHub. Los comandos PowerShell de estos módulos se leyeron o analizaron, y solo algunos se ejecutaron, con PowerShell 7 en Linux. Las medidas de la lección de índices son de una sola máquina. Las definiciones de los códigos de estado HTTP no se compararon con la RFC 9110.

## Sprint 4

El Sprint 3 se cerró el 28/12/2026: el PR 4 entró por squash como `cd07dcd`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux, con Python 3.13 y PostgreSQL 17 en Docker:

- Los comandos de M04, M05 y M06 se ejecutaron en carpetas separadas, como hace un estudiante, cada camino desde el hito anterior, y las salidas mostradas vienen de ellos. Los caminos terminan en Stockhouse 0.3, 0.4 y 0.5, sin ningún problema en el verificador.
- Las suites de los hitos pasan con 108, 150 y 175 pruebas. El verificador rechaza 12, 12 y 3 defectos plantados.
- La suite de 0.5 detecta sus 12 defectos plantados. La suite de 0.4 no ve cuatro de ellos, y uno más hace que se ejecute sin fin. M06 enseña con estos huecos, por eso 0.3 y 0.4 los conservan.
- El experimento de M01 vende unidades que no existen, y el corregido de M04 no. CI repite los dos.
- La escritura de las lecciones encontró defectos en nuestro propio servicio. Ahora el error de la base de datos oculta los valores de la sentencia, que incluían el hash de una contraseña, y una migración que falla cierra su conexión a partir de 0.5. El nombre con mayúscula, que se puede registrar y nunca puede entrar, está escrito como punto abierto.

No verificado: las lecciones en Windows y sin Docker, y sus comandos en Windows PowerShell 5.1. CI ejecuta los hitos y el verificador en Windows, pero no los pasos de las lecciones. Los tiempos y la memoria medidos son de una sola máquina. La pérdida de una clave guardada en su propia transacción se dedujo, no se ejecutó. Las definiciones de los códigos de estado HTTP no se compararon con la RFC 9110. Los defectos plantados demuestran solo que esos defectos se detectan.

## Sprint 5

El Sprint 4 se cerró el 28/12/2026: el PR 5 entró por squash como `6b545e1`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux, con Python 3.13, Docker con Compose y PostgreSQL 17:

- Los comandos de M07 y M08 se ejecutaron en carpetas separadas, como hace un estudiante, de 0.5 a 0.6 y de 0.6 a 1.0. Los caminos terminan con 189 y 204 pruebas, ningún problema en el verificador, y 14 y 16 defectos plantados detectados.
- Una copia limpia de 0.6 y de 1.0 construye su imagen y se inicia con un comando. El proceso no es root, y la imagen tiene solo cuatro nombres. Con la configuración de la tienda, la misma imagen rechaza la contraseña pública y las personas de ejemplo. CI lo repite en Ubuntu.
- Una copia de los datos se restauró en otra base de datos, la base de datos se detuvo y volvió con el servicio activo, y la versión 0.6.0 se ejecutó con los datos de la 1.0.0.
- La escritura de las lecciones encontró huecos en nuestras propias páginas. `delivery.md` ahora dice que una imagen anterior necesita `--no-deps` después de una migración nueva, que `/ready` no lee las filas, y cómo migrar sin detener las ventas. `closing.md` admite que no hay un comando para una contraseña olvidada, y que un 503 puede estar equivocado cuando la conexión se cae en el momento del commit.
- CI encontró una prueba que dependía de la suerte. En 0.5, 0.6 y 1.0, la prueba de la entrega repetida dejó escapar el defecto plantado 4 veces en 20 ejecuciones aquí. Ahora decide el orden y detectó el defecto 20 veces de 20, igual que la de las transferencias opuestas. La respuesta de M06 cuenta esta historia.
- Se abrieron las 76 páginas oficiales de la referencia.

No verificado: los workflows del estudiante en GitHub, que se comprobaron con actionlint y ejecutando sus pasos aquí; la publicación de una imagen o de una release; las lecciones en Windows y con un PostgreSQL instalado. CI en Windows ejecuta los hitos y el verificador con un PostgreSQL nativo, pero ningún contenedor. Las páginas para la próxima persona no las probó alguien que nunca vio el proyecto. El caso del 503 en el momento del commit se encontró leyendo, no se reprodujo. En la referencia, dos anclas de páginas oficiales y el texto de los códigos de estado en la RFC 9110 no se confirmaron. Los tiempos y los tamaños son de una sola máquina.

## Sprint 6

El Sprint 5 se cerró el 28/12/2026: el PR 6 entró por squash como `3cb3eff`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux, con Python 3.13 y PostgreSQL 17 en Docker:

- Las pruebas fijas aceptan las 20 respuestas de los proyectos y desafíos, y rechazan los 20 inicios y los 102 defectos plantados, cada uno con exactamente las pruebas esperadas. CI lo repite todo en Ubuntu, y las respuestas y los inicios en Windows.
- Las pruebas de peticiones simultáneas deciden el orden ellas mismas. Cada una se ejecutó al menos 20 veces, con el mismo resultado.
- Las salidas de las soluciones vienen de ejecuciones reales. El servicio del proyecto de elección propia se construyó de verdad para escribir su ejemplo, y su demostración nunca se presentó a nadie, como dice la página.
- Las respuestas de 15 quizzes se demuestran ejecutándolos, y CI lo repite en los dos sistemas. Las demás se revisaron con lectura, con la documentación o con una ejecución aparte.
- Las personas, tiendas y escuelas son inventadas. El contenido de seguridad es defensivo.

No verificado: los proyectos y desafíos en una máquina Windows, paso a paso como un estudiante; allí CI ejecuta solo sus pruebas. Ninguna otra persona hizo un proyecto de principio a fin, y ninguna persona externa revisó las respuestas modelo. Las horas de cada proyecto son estimaciones. Pasar el verificador no demuestra que el trabajo es bueno: cada página dice lo que el verificador no ve.

Dos límites conocidos quedan para la revisión final. El workflow de ejemplo `release.yml` prueba una imagen y publica otra, construida de nuevo desde el mismo commit; un quiz lo dice abiertamente. La suite de 1.0 no mira el segundo almacén después de una reserva, y un proyecto enseña con ese hueco.

## Sprint 7

El Sprint 6 se cerró el 28/12/2026: el PR 7 entró por squash como `70c1dc2`. El pull request tenía los cuatro checks obligatorios en verde.

Verificado localmente el 28/12/2026 en Linux:

- Leídos en portugués: las lecciones y respuestas de M00 a M08 y la referencia. Los ejemplos largos de código se cortaron en esta lectura, porque los verificadores y las ejecuciones de los sprints anteriores los cubren. Leídos en inglés, durante el Sprint 6 y ahora: los proyectos, quizzes, desafíos, preguntas y simulacros de entrevista. Leídos por muestra: lecciones y respuestas de M02 y M05, un quiz, la mayor parte de los desafíos, un simulacro de entrevista, un proyecto y una página de la referencia en español, y lecciones y respuestas de M04 y M07 en inglés.
- Una comparación de las 142 páginas que existen en tres idiomas encontró el mismo código, los mismos títulos, listas y tablas. Las 4 diferencias que quedan son un nombre de ejemplo traducido, en dos registros de decisiones. Todas se revisaron.
- Corregido: el workflow de release de los hitos 0.6 y 1.0 publicaba una imagen que ninguna prueba había iniciado. Ahora la construye una vez, la inicia, comprueba la respuesta y el usuario sin root, y solo entonces la publica. Los pasos de construir, iniciar y comprobar se ejecutaron localmente en los dos hitos. El inicio de sesión y la publicación no se ejecutaron en ningún lugar, porque eso necesita una etiqueta real en un repositorio del estudiante.
- Corregido: las páginas en portugués y español llamaban a los dos almacenes "North" y "South" en algunos módulos y por los nombres traducidos en otros. Ahora usan los nombres traducidos en el texto y los códigos en los ejemplos.
- Los 102 archivos de otras guías de estudio a los que esta guía enlaza existen en la etiqueta publicada de cada guía.
- El consumidor de referencia acepta los archivos congelados de esta versión y rechaza cada caso inválido de las pruebas. Lee el contenido y nunca lo ejecuta.

Un límite queda a propósito: la suite de 1.0 no mira el segundo almacén después de una reserva, y un proyecto enseña con ese hueco.

No verificado: los enlaces externos de documentación se leyeron en los sprints anteriores y no se abrieron de nuevo. Ningún sitio usa el contenido todavía, así que nadie lo vio allí. Ninguna persona siguió la guía de principio a fin, y pueden quedar errores en las páginas en español e inglés que no se releyeron.

## Sprint 8

El Sprint 7 se cerró el 28/12/2026: el PR 8 entró por squash como `34f4e65`, con los cuatro checks obligatorios en verde en `main`.

Verificado localmente el 28/12/2026 en Linux:

- El mantenedor eligió el símbolo A, un arco de piedras con la piedra superior en su lugar, y el verde oliva `#5C940D` en una lámina con cuatro símbolos y tres colores.
- El verde oliva tiene un contraste de 5,14:1 con el fondo azul marino y de 3,36:1 con el claro, así que sirve para formas, no para texto pequeño. A 24 píxeles, las piedras del arco, el libro y el símbolo de código pierden detalle.
- El nombre de la guía es largo, así que el título del banner es un poco más pequeño que en las otras guías, y los badges de estudio dicen "Capstone".
- Los 27 badges compartidos son iguales, byte a byte, a los de Learning Hub en el commit registrado en la procedencia.
- El README se vio en una simulación de GitHub, en anchos de computadora y móvil, claro y oscuro. Los badges técnicos eran aproximaciones, porque su sitio no estaba accesible desde allí.
- Los números de los badges técnicos vienen de los logs de la ejecución en `main` que indica el README: 72 pruebas del repositorio, 204 pruebas de Stockhouse 1.0, 142 comprobaciones de los ejercicios y 15 quizzes comprobados.
- El README no enlaza las guías de Docker y CI/CD, porque sus versiones 1.0.0 todavía no se han publicado.

Este registro no verifica: el README en el propio GitHub, cómo muestra cada sitio la imagen de vista previa, que el mantenedor sube en la configuración de GitHub, ni Windows y Codex Review, que pertenecen al PR.

## Sprint 9

El Sprint 8 se cerró el 28/12/2026: el mantenedor aprobó el arte y el README, y el PR 9 entró por squash como `e059ba4`, con los cuatro checks obligatorios en verde en `main`.

Verificado el 28/12/2026:

- El README ahora usa los números de esa ejecución en `main`: 83 pruebas del repositorio, 204 pruebas de Stockhouse 1.0, 142 comprobaciones de los ejercicios y 15 quizzes comprobados.
- Los números de las notas de la versión se comparan con el currículo y las evaluaciones, y una prueba demuestra que un número incorrecto se detecta.
- La descripción, el sitio, la licencia MIT y los 20 temas del repositorio corresponden al contenido y no necesitan cambios.
- La primera ejecución de este sprint falló una vez en Windows: la base de datos rechazó o no respondió al paso que prepara un quiz, y el log no decía el motivo. La causa no se conoce. Ahora, un paso que falla muestra su mensaje y el final del log del servidor.
- Este sprint cambia solo la presentación, las notas, los registros y las comprobaciones. Las rutas congeladas son iguales a las de `e059ba4`.

Este registro forma parte de la versión, así que se escribió antes de la etiqueta. La etiqueta, la release y la imagen de vista previa se verifican después de la publicación, fuera de este archivo.
