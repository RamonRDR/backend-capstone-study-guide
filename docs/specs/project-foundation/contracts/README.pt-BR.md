# Contratos preliminares

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Versão 0.1.0. Nenhuma integração está ativa.

## Manifesto do currículo

O [manifesto](../../../../curriculum/manifest.json) é o inventário planejado, conferido com o seu [schema](../../../../schemas/curriculum-manifest.schema.json).

- Os IDs das entradas seguem `mNN.semantic-slug` e não mudam com títulos ou traduções.
- A ordem é a de navegação. Os pré-requisitos só apontam para módulos e entradas anteriores, então ciclos são impossíveis.
- Títulos e objetivos existem em `en`, `pt-BR` e `es`, com o mesmo número de objetivos.
- Um caminho planejado ainda não pode existir. Uma entrada publicada precisa dos três arquivos, e uma aula publicada também precisa da estrutura fixa de seções.

## Referência

Doze categorias, com 100 registros no total. Cada registro tem um título único em toda a referência, a finalidade, um bloco de sintaxe, um bloco de exemplo, um cuidado, a aula que ensina o assunto e uma página oficial. Os títulos e o código são iguais nos três idiomas. O `tests/test_reference.py` confere isso.

## Stockhouse

O [Stockhouse](../../../../stockhouse/0.1/app/main.py) 0.1 lê `STOCKHOUSE_DATABASE_URL`, que deve começar com `postgresql+psycopg://`; sem ela o serviço não inicia, e o erro nunca mostra o valor. `GET /health` devolve 200 e a versão enquanto o processo está vivo. `GET /ready` devolve 200 quando o PostgreSQL responde e 503 quando não responde, e se recupera sem reiniciar. A versão tem uma só fonte, `app/__init__.py`, e começa com o nome da pasta do marco. Os marcos seguintes ampliam este contrato.

O [Stockhouse 0.2](../../../../stockhouse/0.2/app/main.py) mantém as mesmas operações. O `GET /ready` agora também pede cada tabela e coluna que a versão usa: responde 503 com `database not migrated` quando falta alguma e com `database unavailable` quando o PostgreSQL não responde. As migrações rodam em um passo separado, `python -m alembic upgrade head`, e `python -m app.seed` carrega os dados de exemplo e pode rodar de novo. Estar pronto não prova que a versão consegue gravar.

O [Stockhouse 0.3](../../../../stockhouse/0.3/docs/api.md) acrescenta as operações do estoque. Toda mudança de saldo trava a linha, pergunta às regras e grava o movimento na mesma transação. Toda recusa é `application/problem+json`. O cabeçalho opcional `Idempotency-Key` torna seguro repetir um movimento, uma transferência ou uma reserva.

O [Stockhouse 0.4](../../../../stockhouse/0.4/docs/roles.md) pede um token em toda operação, menos em `GET /health`, `GET /ready` e `POST /login`. Só um gerente corrige o estoque e cadastra produtos ou depósitos. As pessoas de exemplo têm uma senha pública e existem só para a prática. Os [riscos abertos](../../../../stockhouse/0.4/docs/security.md) fazem parte do contrato: esta versão não está pronta para uma rede.

O [Stockhouse 0.5](../../../../stockhouse/0.5/docs/testing.md) tem o mesmo comportamento. O `contract.json` é a promessa da API, e `tools/contract.py` encontra o que quebraria um cliente. O `tools/judge.py` planta os defeitos de `tools/defects.json` em cópias, e a suíte precisa perceber cada um.

O [Stockhouse 0.6](../../../../stockhouse/0.6/docs/delivery.md) tem a mesma API. O `compose.yaml` sobe tudo a partir de uma cópia limpa, e o `compose.shop.yaml` executa uma imagem que já existe com regras rígidas, que são o padrão: a senha pública só funciona com `STOCKHOUSE_ENVIRONMENT=practice`. O endereço pode vir do arquivo indicado em `STOCKHOUSE_DATABASE_URL_FILE`. O `tools/version.py` recusa versão, changelog, contrato e tag que não combinam. Os workflows são para o repositório do aluno e nunca rodam neste.

O [Stockhouse 1.0](../../../../stockhouse/1.0/docs/operation.md) acrescenta uma linha de JSON por requisição e o cabeçalho `X-Request-ID`, sempre escolhido pelo serviço. Um erro inesperado responde 500 com o mesmo número. O que falta está na [página de encerramento](../../../../stockhouse/1.0/docs/closing.md): esta versão não está pronta para uma rede.

## Prática

[`practice/check.py`](../../../../practice/check.py) confere um serviço em execução pelo lado de fora, como um cliente faz. Ele recebe o marco, o endereço e o estado do banco, envia requisições só para a própria máquina do aluno, mostra cada problema e termina com 1 quando existe algum. Nunca lê nem executa o código do aluno. [`practice/defects/`](../../../../practice/defects/0.1.json) tem um arquivo por marco, com defeitos plantados e os problemas exatos que cada um deve causar. `scripts/project_smoke.py` prova os dois no CI. Um marco novo traz a sua conferência e os seus defeitos.

## Projetos e avaliações

O [`practice/exercise.py`](../../../../practice/exercise.py) inicia um projeto ou um desafio em uma pasta nova e o confere. Ele copia o trabalho, executa os testes fixos do exercício em um esquema só dele, e nunca muda a pasta do aluno. Quando o exercício pede testes, ele também planta defeitos e espera que os testes do aluno os percebam. Ele executa o código daquela pasta, então use-o só com o seu próprio trabalho.

Cada `exercise.json` indica o marco, os problemas do início e os defeitos plantados, com os testes que precisam falhar. O [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) prova tudo isso. Os arquivos errados de propósito dizem isso nas primeiras linhas. O [`scripts/projects.py`](../../../../scripts/projects.py) compara as páginas dos projetos com os arquivos.

Os arquivos de [`assessments`](../../../../assessments/quizzes.json) são a fonte de `quizzes`, `challenges` e `interviews`. Ninguém edita essas páginas à mão: `python -m scripts.assessments --write` as cria, e o CI recusa uma página diferente. Cada registro tem um ID que não muda e pelo menos uma aula.

## Learning Hub

Um site usa um único commit aprovado, com um lock que ele mesmo guarda. O [contrato](../../../../integration/contract.json) lista os arquivos de dados e os caminhos congelados, a [página de entrega](../../../learning-hub/handoff.pt-BR.md) tem as regras, e o [consumidor de referência](../../../../scripts/consumer.py) as aplica. O CI confere que ele recusa cada caso inválido.
