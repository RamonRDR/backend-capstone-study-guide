# Backend Capstone Study Guide

[English](../../README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

<div align="center">

### Estude. Entenda. Pratique.

<img src="../assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Arco de pedras verde-oliva com a pedra do topo no lugar dentro de chaves de código e hexágono ciano, com um livro aberto. Estude. Entenda. Pratique." width="100%" />

<p align="center"><strong>Escolha seu idioma</strong><br/><sub>Disponível em 3 idiomas</sub></p>
<p align="center">
  <a href="../../README.md"><img src="../assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="README.pt-BR.md"><img src="../assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="README.es.md"><img src="../assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Estude. Entenda. Pratique.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/badge-pt-br.svg" alt="Explore o Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-python-pt-br.svg" alt="Estude Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-git-pt-br.svg" alt="Estude Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-sql-pt-br.svg" alt="Estude SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-terminal-pt-br.svg" alt="Estude Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-http-api-pt-br.svg" alt="Estude HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-fastapi-pt-br.svg" alt="Estude FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-software-testing-pt-br.svg" alt="Estude Software Testing" width="207" height="34" /></a>
  <a href="README.pt-BR.md" title="Guia atual"><img src="../assets/learning-hub/study-backend-capstone-pt-br.svg" alt="Estude Backend Capstone (Guia atual)" width="207" height="34" /></a>
  <br/><sub>Guia atual: Backend Capstone</sub>
</p>
<p align="center"><a href="../specs/project-foundation/overlap-map.pt-BR.md">O que os outros guias já ensinam</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Criado e mantido por Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Tecnologia e integração contínua</strong></p>
<p align="center">
  <a href="../../.github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="../adr/0010-platform-compatibility.pt-BR.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="../../LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/backend-capstone-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Ferramentas e dependências</strong></p>
<p align="center">
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="SQLAlchemy 2.1.10" src="https://img.shields.io/badge/SQLAlchemy-2.1.10-176B87" /></a>
  <a href="../../stockhouse/1.0/requirements/runtime.in"><img alt="Alembic 1.20.1" src="https://img.shields.io/badge/Alembic-1.20.1-176B87" /></a>
  <a href="../../stockhouse/1.0/compose.yaml"><img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-176B87" /></a>
  <a href="../adr/0003-dependency-policy.pt-BR.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Testes e execução</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Repository tests 72 PASS" src="https://img.shields.io/badge/Repository%20tests-72%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Stockhouse 1.0 tests 204 PASS" src="https://img.shields.io/badge/Stockhouse%201.0%20tests-204%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Exercise proofs 142 PASS" src="https://img.shields.io/badge/Exercise%20proofs-142%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Proved quizzes 15 PASS" src="https://img.shields.io/badge/Proved%20quizzes-15%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentação e integridade do repositório</strong></p>
<p align="center">
  <a href="../curriculum.pt-BR.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="../learning-hub/handoff.pt-BR.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Engenharia e desenvolvimento</strong></p>
<p align="center">
  <a href="../../projects/supplier-registry/README.pt-BR.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-3F6B0A" /></a>
  <a href="../../reference/README.pt-BR.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-3F6B0A" /></a>
  <a href="../specs/project-foundation/specification.pt-BR.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-3F6B0A" /></a>
</p>

<sub>Registro verificado: <a href="https://github.com/RamonRDR/backend-capstone-study-guide/actions/runs/52286584711">GitHub Actions run 52286584711</a>, main 34f4e65, árvore c6eea915, 28/12/2026 UTC. Os números são dessa execução no Ubuntu, não ao vivo. No Windows, os defeitos plantados dos exercícios não rodam. Os grupos são diferentes: não some os números.</sub>
<!-- technical-badges:end -->

</div>

Um guia gratuito e independente em que você constrói um serviço de backend do começo ao fim, em inglês, português e espanhol. Você transforma o pedido de um cliente em um plano, desenha a API e o banco de dados, protege o estoque contra requisições simultâneas, testa, empacota, documenta e demonstra a versão 1.0.0. O projeto é o Stockhouse, a API de estoque de uma empresa fictícia, com Python, FastAPI e PostgreSQL.

**Estado:** em desenvolvimento. Os 12 módulos estão publicados, e a versão 1.0.0 ainda não foi lançada.

## Como estudar

Comece pelo M00 e siga a ordem da tabela abaixo. O [currículo completo](../curriculum.pt-BR.md) lista todas as entradas. O seu serviço cresce em uma pasta sua, por sete marcos. A pasta `stockhouse` tem o código pronto de cada um, então você pode comparar com o seu ou recomeçar de qualquer ponto. Quando terminar um marco, um [verificador](../../practice/check.py) testa o seu serviço e diz o que ainda falta. Só depois abra as respostas do módulo.

Depois das aulas, use o M09 para os projetos, o M10 para consulta e o M11 para quizzes, desafios e simulados de entrevista.

## Pré-requisitos

Você precisa ler e escrever Python simples e conhecer o básico de SQL, HTTP, Git, FastAPI e testes automatizados. O guia não ensina isso de novo desde o começo: a aula [Conferir se você está pronto](../../modules/m00/readiness-check/README.pt-BR.md) tem tarefas curtas e diz que parte dos outros guias revisar.

Para seguir o projeto, você precisa de Git, Python 3.12 ou mais recente, e Docker ou PostgreSQL 17. A aula [Preparar o ambiente](../../modules/m00/preparing-the-environment/README.pt-BR.md) mostra os dois caminhos. Sem o Docker, algumas partes de containers do M07 e do M08 ficam só para leitura. Nenhuma conta ou serviço pago é necessário, e os dados são fictícios.

O CI testa todos os marcos no Ubuntu, com o PostgreSQL no Docker, e no Windows, com o PostgreSQL instalado. O macOS não foi testado.

## Trilha de estudo

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Módulo</th><th scope="col">Primeira entrada</th><th scope="col">Entradas</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Primeiros passos</td><td><a href="../../modules/m00/what-is-a-capstone/README.pt-BR.md">O que é um capstone</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>Do pedido ao plano</td><td><a href="../../modules/m01/asking-the-right-questions/README.pt-BR.md">Fazer as perguntas certas</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Arquitetura e contrato</td><td><a href="../../modules/m02/naming-the-domain/README.pt-BR.md">Dar nome ao domínio</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Dados e migrações</td><td><a href="../../modules/m03/from-domain-to-tables/README.pt-BR.md">Do domínio às tabelas</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Regras e fluxos</td><td><a href="../../modules/m04/first-complete-slice/README.pt-BR.md">A primeira fatia completa</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Acesso e segurança básica</td><td><a href="../../modules/m05/who-may-do-what/README.pt-BR.md">Quem pode fazer o quê</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Testes do serviço</td><td><a href="../../modules/m06/a-test-plan-by-risk/README.pt-BR.md">Um plano de testes por risco</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Container e pipeline</td><td><a href="../../modules/m07/an-image-for-stockhouse/README.pt-BR.md">Uma imagem para o Stockhouse</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Operação e entrega</td><td><a href="../../modules/m08/logs-that-answer-questions/README.pt-BR.md">Logs que respondem perguntas</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Projetos práticos</td><td><a href="../../projects/supplier-registry/README.pt-BR.md">Supplier Registry</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Referência do capstone</td><td><a href="../../reference/requirements-and-issues/README.pt-BR.md">Requisitos e issues</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Prática e entrevistas técnicas</td><td><a href="../../quizzes/junior/README.pt-BR.md">Quiz Junior</a></td><td align="right">8</td></tr>
</tbody>
</table>

Módulos: 12 · Entradas: 96 · Projetos: 8 · Quizzes: 36 · Desafios: 12 · Perguntas técnicas: 24 · Simulados: 3

## Prática e entrevistas

- **Projetos:** [Supplier Registry](../../projects/supplier-registry/README.pt-BR.md) é o primeiro de oito, cada um com rubrica e solução separada.
- **Quizzes:** [Junior](../../quizzes/junior/README.pt-BR.md) · [Mid-level](../../quizzes/mid/README.pt-BR.md) · [Senior](../../quizzes/senior/README.pt-BR.md)
- **Desafios:** [doze cópias do Stockhouse com defeito para corrigir](../../challenges/README.pt-BR.md), com um verificador.
- **Entrevistas:** [perguntas técnicas](../../interviews/questions/README.pt-BR.md) e simulados: [Junior](../../interviews/mocks/junior/README.pt-BR.md) · [Mid-level](../../interviews/mocks/mid/README.pt-BR.md) · [Senior](../../interviews/mocks/senior/README.pt-BR.md)

Os níveis são metas de estudo, sem promessa de emprego nem de certificação.

## Identidade visual

A [identidade visual V1](../assets/learning-hub/README.pt-BR.md) tem a marca, os créditos e os arquivos para baixar.

## Mais sobre o guia

- [Roadmap](../roadmap.pt-BR.md)
- [Entrega para o Learning Hub](../learning-hub/handoff.pt-BR.md)
- [Especificação](../specs/project-foundation/specification.pt-BR.md)
- [O que os outros guias já ensinam](../specs/project-foundation/overlap-map.pt-BR.md)
- [Como contribuir](CONTRIBUTING.pt-BR.md)
- [Licença MIT](../../LICENSE)

Ramon Rodriguez mantém este projeto independente. A Lumen, cliente do projeto, e as pessoas dela são inventadas.
