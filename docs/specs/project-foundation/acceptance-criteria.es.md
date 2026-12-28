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
- [ ] AC-03.06 · La misma demostración pasa en Ubuntu y Windows
- [ ] AC-03.07 · CI aprobado en Ubuntu y Windows, con logs leídos
- [ ] AC-03.08 · Codex Review y auditoría separada en el HEAD exacto
- [ ] AC-03.09 · Squash autorizado y verificación de main después del merge
