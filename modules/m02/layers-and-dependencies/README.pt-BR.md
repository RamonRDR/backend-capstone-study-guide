# Camadas e dependências

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir que parte pode conhecer qual outra e conferir essa regra no código

## Pré-requisitos

[Dar nome ao domínio](../naming-the-domain/README.pt-BR.md), e `my-stockhouse` com os dez testes passando.

## Conceitos

Quando um arquivo importa outro, depende dele: uma mudança lá pode quebrar aqui. No 0.1 isso é fácil de acompanhar, porque são só quatro arquivos. O serviço vai crescer, e se todo arquivo pode importar todos os outros, uma coluna nova no banco pode obrigar você a editar as rotas.

Uma camada é um grupo de código com uma responsabilidade e uma regra sobre quem ele pode conhecer. O Stockhouse começa com esta regra:

| Arquivo | Responsabilidade | Não pode conhecer |
|---|---|---|
| `main.py` | Receber requisições e responder | SQLAlchemy e Psycopg |
| `database.py` | Falar com o PostgreSQL | FastAPI e `main.py` |
| `settings.py` | Ler o ambiente | Todos os outros |

O quarto arquivo, `__init__.py`, só guarda a versão. As dependências vão em uma direção: `main.py` conhece os outros dois, e nenhum deles o conhece de volta. O custo é que um recurso simples mexe em dois ou três arquivos. Para um script pequeno seria demais. Mais camadas também seriam demais para este serviço hoje.

Uma regra que vive só em um documento é esquecida na pressa. Esta pode ser um teste. Para ver mais camadas em uma aplicação maior, leia [camada de serviço](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m03/service-layer/README.pt-BR.md), que é opcional.

## Exemplos

Crie `tests/test_layers.py`. O módulo `ast` do Python lê um arquivo e lista os imports sem executá-lo:

```python
"""The rule of docs/decisions/0001: which part of the service may know which library."""
import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"
FORBIDDEN = {
    "main.py": {"sqlalchemy", "psycopg"},
    "database.py": {"fastapi", "app.main"},
    "settings.py": {"fastapi", "sqlalchemy", "psycopg", "app.main", "app.database"},
}


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.add(node.module)
    return found


@pytest.mark.parametrize("name", FORBIDDEN)
def test_a_layer_does_not_know_the_forbidden_ones(name):
    wrong = [module for module in imports(APP / name) for banned in FORBIDDEN[name]
             if module == banned or module.startswith(banned + ".")]
    assert wrong == []
```

```bash
python -m pytest -q
```

Ele passa de primeira, porque o seu código já obedece à regra. Um teste que você nunca viu falhar prova pouco, então plante uma violação. Acrescente esta linha aos imports de `app/main.py` e execute os testes de novo:

```python
from sqlalchemy import text
```

## Resultados esperados

A primeira execução e, depois, a que tem o import plantado, encurtada:

```text
13 passed in 0.19s
```

```text
E       AssertionError: assert ['sqlalchemy'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[main.py]
1 failed, 12 passed in 0.19s
```

A mensagem cita o arquivo e a biblioteca. Os outros testes passam, porque o serviço continua funcionando: a regra é sobre a próxima mudança, não sobre hoje. Isto foi executado no Linux com o PostgreSQL 17 no Docker. Apague a linha plantada.

## Erros comuns

Criar pastas vazias chamadas `services` e `repositories` porque um projeto grande tem: uma camada sem regra é só um caminho mais longo. Apagar uma linha de `FORBIDDEN` para o teste passar: isso muda a decisão, então precisa de um motivo. Esquecer de incluir um arquivo novo na lista: o teste não olha arquivos que não conhece.

## Segurança

Uma só direção também limita o que pode vazar. Só `database.py` trata os erros do PostgreSQL, cujos textos podem trazer nomes de tabelas ou do usuário. Se as rotas nunca veem esses erros, não têm como copiá-los para uma resposta por acidente.

## Atividade guiada

Antes de cada execução, escreva se o teste vai perceber a mudança. Tente uma de cada vez e desfaça.

1. Em `app/settings.py`, acrescente `from app.database import build_engine`.
2. Em `app/main.py`, escreva `from sqlalchemy import text` dentro da função `health`, antes do `return`.
3. Em `app/settings.py`, acrescente `from app import database`.

Uma delas passa e não deveria. Descubra o motivo na função `imports` e conserte. Depois responda sem executar: se uma rota chama `request.app.state.engine.connect()`, o teste percebe? Faça o commit do teste e compare com a [resposta](../answers/README.pt-BR.md#camadas-e-dependências).

## Resumo

Decida quem pode conhecer quem, mantenha uma direção só e deixe um teste lembrar disso. Use tantas camadas quantas consegue explicar hoje, e nenhuma a mais.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Dar nome ao domínio](../naming-the-domain/README.pt-BR.md) · [Próxima: Escolher entre alternativas](../choosing-between-options/README.pt-BR.md)
