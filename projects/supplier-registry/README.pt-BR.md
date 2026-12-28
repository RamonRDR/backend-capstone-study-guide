# Supplier Registry

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Acrescentar fornecedores ao Stockhouse, da tabela à rota testada.

**Nível:** Junior · **Tempo:** 4-6 horas · **Antes:** [Limitar o que entra](../../modules/m05/limiting-input/README.pt-BR.md), [Testar com o PostgreSQL](../../modules/m06/testing-with-postgresql/README.pt-BR.md)

## Contexto

A Marina escreve: "Os contatos dos nossos fornecedores estão em três cadernos e um celular. Quando as lâmpadas acabam, perco meia hora procurando o e-mail da fábrica. Quero uma lista só: um código curto, o nome e o e-mail de pedidos. Os vendedores podem consultar, mas só gerentes mudam. Mais uma coisa: a fábrica do norte e a do sul são dois fornecedores com o mesmo e-mail."

Você leva isso da tabela à rota testada, sem ajuda. O Stockhouse já faz algo parecido com produtos e depósitos. Parte do trabalho é achar o que dá para reaproveitar e perceber onde um fornecedor é diferente.

## Requisitos

1. Uma migração depois da `0004` cria a tabela `suppliers`, com `id`, `code`, `name` e `email`. A classe `Supplier` em `app/models.py` a descreve. Nenhuma coluna pode ficar vazia, e o `downgrade` remove a tabela.

2. O `code` segue a regra de um depósito: letras maiúsculas, números e hifens simples, até 20 caracteres. Ele nunca se repete. O próprio banco recusa um código repetido e um código em outro formato, também quando alguém digita SQL.

3. O `email` tem um `@` com alguma coisa de cada lado, nenhum espaço e até 254 caracteres. O `name` segue a regra dos outros nomes. Um campo desconhecido é recusado.

4. `POST /suppliers` recebe `code`, `name` e `email`, e responde 201 com os mesmos três campos. Só um gerente pode usá-lo. Um código repetido recebe 409, `/problems/already-exists`, e não muda nada, também quando duas requisições iguais chegam juntas.

5. `GET /suppliers/{code}` responde um fornecedor, ou 404. `GET /suppliers` responde `items` e `next` na ordem dos códigos, com `after` e `limit` como em `GET /products`. Qualquer pessoa que fez login pode ler.

6. Os seus testes ficam em `tests/test_suppliers.py`. Eles percebem quando a próxima página nunca vem, quando um vendedor pode cadastrar e quando um campo desconhecido é ignorado.

7. Nada do que o 1.0 prometeu quebra. Atualize o `contract.json` com `python tools/contract.py save` e o número de operações fechadas em `tests/test_access.py`, e deixe a suíte inteira passando.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/supplier-registry ../supplier-registry
cd ../supplier-registry
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA suppliers"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dsuppliers"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dsuppliers"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/supplier-registry ../supplier-registry
```

O primeiro teste já existe, em [tests/test_suppliers.py](../../practice/m09/supplier-registry/start/tests/test_suppliers.py), e a maioria dos outros falta de propósito. Uma boa primeira fatia é o menor caminho que um gerente consegue usar: a tabela, uma função, uma rota e esse teste. Depois acrescente um requisito de cada vez.

## O que o verificador vê

Ele executa testes fixos em uma cópia da sua pasta: as rotas, as recusas com o nome do campo errado, as páginas, a tabela, a migração para baixo e para cima, e duas requisições iguais cuja ordem o teste decide. Depois executa `tests/test_suppliers.py` e planta três defeitos em código compartilhado para ver se os seus testes percebem. Ele procura o texto de `page` em `app/catalog.py`, `check_manager` em `app/rules.py` e `Body` em `app/schemas.py`, então use os três e deixe-os como estão.

Ele não vê se você copiou uma regra em vez de reaproveitá-la, se os nomes dos seus testes explicam alguma coisa ou se `docs/api.md` ainda diz a verdade. A rubrica serve para isso. Abra a [solução](solution/README.pt-BR.md) só depois de usá-la.

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Reaproveitamento | A regra do código está escrita de novo em vários lugares | O formato é reaproveitado, e a paginação é uma cópia | `Code`, `Name` e `page` são usados, e só o e-mail é novo |
| Proteção dos dados | Só a API confere | O banco confere, e uma repetição simultânea responde 500 | O banco decide, e o código transforma a recusa dele em 409 |
| Testes | Só o caminho feliz | Recusas também, e um deles confere várias regras de uma vez | Cada nome diz uma regra, e você viu cada teste falhar uma vez |
| Entrega | Um commit com tudo | Commits pequenos, e documentos do 1.0 | Commits por fatia, e `docs/api.md`, `docs/roles.md` e `docs/domain.md` atualizados |

## Extensões

1. Um fornecedor muda de e-mail. Que operação você acrescenta, quem pode usá-la e o que se perde se você só sobrescrever o valor?
2. A Marina quer saber que fornecedor vende cada produto. Um produto pode ter dois fornecedores. Desenhe as tabelas antes de escrever qualquer coisa.
3. Alguém digita `Orders@BrightCo.example` e depois `orders@brightco.example`. É o mesmo endereço? Decida o que guardar.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Próximo: Low Stock Report](../low-stock-report/README.pt-BR.md)
