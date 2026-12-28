# Auditoría

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Verificado localmente el 28/12/2026 en Linux:

- El validador de la fundación, el validador del currículo y las pruebas unitarias pasan, solo con la biblioteca estándar.
- Stockhouse 0.1 supera sus pruebas con PostgreSQL 17 en Docker y con PostgreSQL 16 instalado directamente. En ambos inicia, informa su versión, sigue activo cuando la base de datos se detiene y vuelve a estar listo cuando la base de datos regresa.
- Todo enlace del mapa de superposición lleva a un archivo que existe en la release publicada, en los tres idiomas.

Repositorio verificado por lectura el 28/12/2026: público, MIT, `main` en `2c64c2e`. El ruleset `main protection` (30489965) está activo y exige los cuatro checks en modo estricto.

Este registro no verifica: los runners de GitHub ni Codex Review. Su evidencia queda en el PR.
