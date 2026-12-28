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
