# Especificação

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Meta: v1.0.0, ID do guia `backend-capstone-study-guide`, público sob a licença MIT. Ao concluir o guia, o aluno levou um serviço de estoque do pedido de um cliente até a versão 1.0.0 e consegue demonstrá-lo, corrigi-lo e defender as decisões dele.

## Escopo

- **Incluído:** requisitos, critérios de aceite, decisões de arquitetura, contrato da API, PostgreSQL, migrações, regras de estoque, concorrência, autenticação, testes, container, pipeline, documentação, diagnóstico, demonstração e revisão com rubrica.
- **Fora:** frontend, microsserviços, filas, Redis, nuvem, Kubernetes, macOS e serviços pagos. Segurança avançada pertence a uma etapa posterior da trilha.

## Pré-requisitos

- **Necessário:** Python, Git, terminal, SQL, HTTP, uma primeira API com FastAPI e testes automatizados, em nível básico.
- **Recomendado antes do M07:** noções de containers e de GitHub Actions.
- **Ferramentas:** Python 3.12, Git e PostgreSQL 17, em container ou instalado diretamente. O Docker só é necessário nas aulas de container do M07. Cada aula também pode ser lida sem instalar nada.
- **Custo:** nenhum.

## Metas por senioridade

São metas de estudo, sem promessa de cargo ou certificação.

- **Junior:** entrega uma fatia completa com o teste dela, corrige um defeito a partir de uma issue e apresenta o serviço.
- **Mid-level:** protege o saldo contra pedidos simultâneos, muda o banco sem perder dados e mantém o pipeline.
- **Senior:** justifica decisões e o que ficou de fora, avalia riscos e recupera um serviço herdado.

## Marcos

Cada marco funciona sozinho. Veja a [ADR-0005](../../adr/0005-stockhouse-project.pt-BR.md).

| Marco | Depois do | O que já funciona |
|---|---|---|
| 0.1 | M02 | A API diz se está no ar e pronta. O aluno escreve o plano, as decisões e o contrato; há um exemplo em `docs` do 0.2 |
| 0.2 | M03 | Banco criado por migração, com dados iniciais |
| 0.3 | M04 | Entradas, saídas, transferências e reservas |
| 0.4 | M05 | Login, papéis e registro de quem fez o quê |
| 0.5 | M06 | Suíte de testes completa, com banco real |
| 0.6 | M07 | Um comando sobe tudo; o pipeline testa e empacota |
| 1.0 | M08 | Defeitos corrigidos, documentação e demonstração |

## Currículo planejado

| ID | Módulo | Entradas |
|---|---|---:|
| M00 | Primeiros passos | 7 |
| M01 | Do pedido ao plano | 8 |
| M02 | Arquitetura e contrato | 8 |
| M03 | Dados e migrações | 8 |
| M04 | Regras e fluxos | 8 |
| M05 | Acesso e segurança básica | 7 |
| M06 | Testes do serviço | 7 |
| M07 | Container e pipeline | 8 |
| M08 | Operação e entrega | 7 |
| M09 | Projetos práticos | 8 |
| M10 | Referência do capstone | 12 |
| M11 | Prática e entrevistas técnicas | 8 |

Total: 96 entradas planejadas (68 aulas, 8 projetos, 12 categorias de referência, 8 capítulos de avaliação). O [manifesto](../../../curriculum/manifest.json) diz quais estão publicadas.

## Projetos

- Junior: Supplier Registry. Acrescentar fornecedores ao Stockhouse, da tabela à rota testada.
- Junior: Low Stock Report. Responder que produtos precisam ser comprados, com uma consulta e um relatório conferidos à mão.
- Junior: Defect from an Issue. Corrigir um defeito a partir só da issue de um usuário e deixar um teste de regressão.
- Mid-level: Expiring Reservations. Dar um prazo às reservas e devolver o estoque uma vez só, mesmo com pedidos simultâneos.
- Mid-level: Repeatable CSV Import. Importar um arquivo CSV que pode ser enviado de novo, com um relatório das linhas recusadas.
- Mid-level: Table Change without Data Loss. Separar uma coluna em uso em uma tabela nova sem perder dados nem parar a versão anterior.
- Senior: Inherited Service Rescue. Assumir um serviço com defeitos, ordenar o trabalho por risco e entregá-lo estável.
- Senior: Your Own Service. Levar um serviço da sua escolha do pedido a uma demonstração revisada com rubrica.

Perfil Standard: 36 quizzes (12/12/12), 12 desafios (4/4/4), 24 perguntas técnicas (8/8/8), 8 projetos (3/3/2) e 3 simulados de entrevista (1/1/1; 30/45/60 minutos), na ordem Junior/Mid-level/Senior. São 75 registros de avaliação mais 8 projetos. Idiomas não multiplicam as contagens, e a dificuldade é registrada separadamente da senioridade recomendada.
