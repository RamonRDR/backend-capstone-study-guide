# Backend Capstone Study Guide

[English](../../README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

<div align="center">

### Estudia. Comprende. Practica.

<img src="../assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Arco de piedras verde oliva con la piedra superior en su lugar dentro de llaves de código y hexágono cian, con un libro abierto. Estudia. Comprende. Practica." width="100%" />

<p align="center"><strong>Elige tu idioma</strong><br/><sub>Disponible en 3 idiomas</sub></p>
<p align="center">
  <a href="../../README.md"><img src="../assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="README.pt-BR.md"><img src="../assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="README.es.md"><img src="../assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Estudia. Comprende. Practica.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/badge-es.svg" alt="Explora Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-python-es.svg" alt="Estudia Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-git-es.svg" alt="Estudia Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-sql-es.svg" alt="Estudia SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-terminal-es.svg" alt="Estudia Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-http-api-es.svg" alt="Estudia HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-fastapi-es.svg" alt="Estudia FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-software-testing-es.svg" alt="Estudia Software Testing" width="207" height="34" /></a>
  <a href="README.es.md" title="Guía actual"><img src="../assets/learning-hub/study-backend-capstone-es.svg" alt="Estudia Backend Capstone (Guía actual)" width="207" height="34" /></a>
  <br/><sub>Guía actual: Backend Capstone</sub>
</p>
<p align="center"><a href="../specs/project-foundation/overlap-map.es.md">Lo que ya enseñan las otras guías</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Creado y mantenido por Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Tecnología e integración continua</strong></p>
<p align="center">
  <a href="../../.github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="../adr/0010-platform-compatibility.es.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="../../LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Herramientas y dependencias</strong></p>
<p align="center">
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="SQLAlchemy 2.1.10" src="https://img.shields.io/badge/SQLAlchemy-2.1.10-176B87" /></a>
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="Alembic 1.20.1" src="https://img.shields.io/badge/Alembic-1.20.1-176B87" /></a>
  <a href="../../stockhouse/1.0/compose.yaml"><img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-176B87" /></a>
  <a href="../adr/0003-dependency-policy.es.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Pruebas y ejecución</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Repository tests 72 PASS" src="https://img.shields.io/badge/Repository%20tests-72%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Stockhouse 1.0 tests 204 PASS" src="https://img.shields.io/badge/Stockhouse%201.0%20tests-204%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Exercise proofs 142 PASS" src="https://img.shields.io/badge/Exercise%20proofs-142%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Proved quizzes 15 PASS" src="https://img.shields.io/badge/Proved%20quizzes-15%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentación e integridad del repositorio</strong></p>
<p align="center">
  <a href="../curriculum.es.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="../learning-hub/handoff.es.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Ingeniería y desarrollo</strong></p>
<p align="center">
  <a href="../../projects/supplier-registry/README.es.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-3F6B0A" /></a>
  <a href="../../reference/README.es.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-3F6B0A" /></a>
  <a href="../specs/project-foundation/specification.es.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-3F6B0A" /></a>
</p>

<sub>Registro verificado: <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711">GitHub Actions run 52286584711</a>, main 34f4e65, árbol c6eea915, 28/12/2026 UTC. Los números son de esa ejecución en Ubuntu, no en vivo. En Windows, los defectos plantados de los ejercicios no se ejecutan. Los grupos son diferentes: no sumes los números.</sub>
<!-- technical-badges:end -->

</div>

Una guía gratuita e independiente en la que construyes un servicio de backend de principio a fin, en inglés, portugués y español. Conviertes el pedido de un cliente en un plan, diseñas la API y la base de datos, proteges las existencias frente a peticiones simultáneas, pruebas, empaquetas, documentas y demuestras la versión 1.0.0. El proyecto es Stockhouse, la API de existencias de una empresa ficticia, con Python, FastAPI y PostgreSQL.

**Estado:** en desarrollo. Los 12 módulos están publicados, y la versión 1.0.0 todavía no se ha lanzado.

## Cómo estudiar

Empieza por M00 y sigue el orden de la tabla de abajo. El [currículo completo](../curriculum.es.md) lista todas las entradas. Tu servicio crece en una carpeta tuya, a lo largo de siete hitos. La carpeta `stockhouse` tiene el código terminado de cada uno, así que puedes compararlo con el tuyo o empezar de nuevo desde cualquier punto. Cuando termines un hito, un [verificador](../../practice/check.py) prueba tu servicio y dice qué falta todavía. Solo después abre las respuestas del módulo.

Después de las lecciones, usa M09 para los proyectos, M10 para consulta y M11 para quizzes, desafíos y simulacros de entrevista.

## Prerrequisitos

Necesitas leer y escribir Python sencillo y conocer lo básico de SQL, HTTP, Git, FastAPI y pruebas automatizadas. La guía no lo enseña de nuevo desde el principio: la lección [Comprobar si estás listo](../../modules/m00/readiness-check/README.es.md) tiene tareas cortas y dice qué parte de las otras guías repasar.

Para seguir el proyecto, necesitas Git, Python 3.12 o más reciente, y Docker o PostgreSQL 17. La lección [Preparar el entorno](../../modules/m00/preparing-the-environment/README.es.md) muestra los dos caminos. Sin Docker, algunas partes de contenedores de M07 y M08 quedan solo para leer. No hace falta ninguna cuenta ni servicio de pago, y los datos son ficticios.

El CI prueba todos los hitos en Ubuntu, con PostgreSQL en Docker, y en Windows, con PostgreSQL instalado. macOS no se probó.

## Ruta de estudio

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Módulo</th><th scope="col">Primera entrada</th><th scope="col">Entradas</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Primeros pasos</td><td><a href="../../modules/m00/what-is-a-capstone/README.es.md">Qué es un capstone</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>Del pedido al plan</td><td><a href="../../modules/m01/asking-the-right-questions/README.es.md">Hacer las preguntas correctas</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Arquitectura y contrato</td><td><a href="../../modules/m02/naming-the-domain/README.es.md">Nombrar el dominio</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Datos y migraciones</td><td><a href="../../modules/m03/from-domain-to-tables/README.es.md">Del dominio a las tablas</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Reglas y flujos</td><td><a href="../../modules/m04/first-complete-slice/README.es.md">La primera porción completa</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Acceso y seguridad básica</td><td><a href="../../modules/m05/who-may-do-what/README.es.md">Quién puede hacer qué</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Pruebas del servicio</td><td><a href="../../modules/m06/a-test-plan-by-risk/README.es.md">Un plan de pruebas por riesgo</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Contenedor y pipeline</td><td><a href="../../modules/m07/an-image-for-stockhouse/README.es.md">Una imagen para Stockhouse</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Operación y entrega</td><td><a href="../../modules/m08/logs-that-answer-questions/README.es.md">Logs que responden preguntas</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Proyectos prácticos</td><td><a href="../../projects/supplier-registry/README.es.md">Supplier Registry</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Referencia del capstone</td><td><a href="../../reference/requirements-and-issues/README.es.md">Requisitos e issues</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Práctica y entrevistas técnicas</td><td><a href="../../quizzes/junior/README.es.md">Quiz Junior</a></td><td align="right">8</td></tr>
</tbody>
</table>

Módulos: 12 · Entradas: 96 · Proyectos: 8 · Quizzes: 36 · Desafíos: 12 · Preguntas técnicas: 24 · Simulacros: 3

## Práctica y entrevistas

- **Proyectos:** [Supplier Registry](../../projects/supplier-registry/README.es.md) es el primero de ocho, cada uno con rúbrica y solución separada.
- **Quizzes:** [Junior](../../quizzes/junior/README.es.md) · [Mid-level](../../quizzes/mid/README.es.md) · [Senior](../../quizzes/senior/README.es.md)
- **Desafíos:** [doce copias de Stockhouse con defectos para corregir](../../challenges/README.es.md), con un verificador.
- **Entrevistas:** [preguntas técnicas](../../interviews/questions/README.es.md) y simulacros: [Junior](../../interviews/mocks/junior/README.es.md) · [Mid-level](../../interviews/mocks/mid/README.es.md) · [Senior](../../interviews/mocks/senior/README.es.md)

Los niveles son metas de estudio, sin promesa de empleo ni de certificación.

## Identidad visual

La [identidad visual V1](../assets/learning-hub/README.es.md) tiene la marca, los créditos y los archivos para descargar.

## Más sobre la guía

- [Roadmap](../roadmap.es.md)
- [Entrega para Learning Hub](../learning-hub/handoff.es.md)
- [Especificación](../specs/project-foundation/specification.es.md)
- [Qué enseñan ya las otras guías](../specs/project-foundation/overlap-map.es.md)
- [Cómo contribuir](CONTRIBUTING.es.md)
- [Licencia MIT](../../LICENSE)

Ramon Rodriguez mantiene este proyecto independiente. Lumen, la clienta del proyecto, y sus personas son inventadas.
