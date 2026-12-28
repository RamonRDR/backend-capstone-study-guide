# Avaliar a suíte

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Plantar defeitos no Stockhouse e descobrir quais os testes não percebem

## Pré-requisitos

[Testar migrações](../testing-migrations/README.pt-BR.md), com tudo em commits, incluindo o conserto de `migrations/env.py`.

## Conceitos

Uma suíte verde tem duas explicações: o serviço está certo, ou os testes não olham. Durante este módulo você separou as duas à mão: quebrou o código, executou os testes e desfez a mudança. Um programa pode fazer isso por você, com uma lista de defeitos que você escolhe.

`tools/judge.py` copia o projeto para uma pasta temporária, planta um defeito, executa a suíte em um esquema próprio e escreve **caught** (percebido) ou **MISSED** (não percebido). A lista, `tools/defects.json`, tem doze. Cada um é um erro que uma pessoa poderia mesmo cometer, tirado dos riscos de `docs/testing.md`. Um defeito não percebido não é um problema do serviço. É um buraco na rede.

O custo é o tempo, uma execução da suíte para cada defeito, e a escolha. Doze de doze não significa "sem defeitos". Significa que esses doze não conseguem voltar em silêncio.

## Exemplos

Traga o juiz e a lista dele, e execute:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/judge.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/defects.json tools/
python tools/judge.py
```

Ele escreve uns cinco defeitos e então para de escrever. Se nada novo aparecer por dois minutos, aperte Ctrl+C; um erro longo é normal aqui. O sexto defeito é "the page repeats a movement": cada página começa com a última linha da anterior. Olhe `read_pages`, em `tests/test_catalog.py`. Ela tem `while True`, e com esse defeito a última página nunca chega. Um teste que nunca termina não é um teste que falha, então dê um limite a ele:

```python
def read_pages(shop, path, limit, between=lambda: None):
    seen, after = [], None
    for _ in range(20):  # with a defect, the pages may never end
        page = shop.get(path, params={"limit": limit} | ({"after": after} if after else {})).json()
        seen += page["items"]
        after = page["next"]
        if after is None:
            return seen
        between()
    raise AssertionError("the pages do not end")
```

Julgue só esse defeito, por uma parte do nome, e depois todos:

```bash
python tools/judge.py "the page"
python tools/judge.py
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker, em 56 s com quatro núcleos. Esta é a primeira metade; os outros seis foram percebidos:

```text
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  transfers lock in the order of the request
        FAILED tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
MISSED  the state of a reservation is read without a lock
caught  units set aside can be sold
        FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-20--10-5]
MISSED  a closed reservation still reduces the list
caught  the page repeats a movement
        FAILED tests/test_catalog.py::test_pages_give_each_item_once[1]
10 of 12 defects caught.
```

O contrato que esquece uma recusa e a migração que perde correções também não seriam percebidos pela suíte do 0.4. Você fechou esses dois buracos nas últimas aulas.

## Erros comuns

Escolher defeitos que você sabe que os testes percebem: o número fica bonito e não ensina nada. Contar uma quebra como percebido: um defeito que estraga um import não prova nada sobre as suas verificações, então leia qual teste falhou. Mudar o serviço para agradar o juiz: quando um defeito escapa, quem muda é o teste. Executar o juiz a cada arquivo salvo: use quando a suíte mudar ou antes de uma entrega.

## Segurança

O juiz nunca altera os seus arquivos: os defeitos só existem nas cópias, que ele apaga. Os esquemas dele se chamam `stockhouse_judge_` e um número. Se você o interromper e um ficar para trás, a próxima execução o remove. Nunca copie uma linha de `defects.json` para o serviço.

## Atividade guiada

1. "The state of a reservation is read without a lock" escapa de `test_a_reservation_is_delivered_once_by_twenty_requests`, em `tests/test_stock.py`, que foi escrito exatamente para isso. Siga a segunda entrega com os números do teste e descubra quem a recusa. Mude os números, não o serviço.
2. "A closed reservation still reduces the list" não tem nenhum teste. Escreva-o em `tests/test_catalog.py`, para uma reserva liberada e uma entregue, com `GET /products`.
3. Execute o juiz até ele dizer 12 de 12 e faça o commit. Depois termine o marco. Estes arquivos juntam todos os testes simultâneos e acrescentam um teste do custo de uma senha:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_simultaneous.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_stock.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_access.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_catalog.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/app/main.py app/
```

Em `app/__init__.py`, mude a versão para `0.5.0`. Preveja qual teste falha agora e conserte. Atualize os arquivos citados em `docs/testing.md`. Com o serviço reiniciado, migrado e com os dados de exemplo, execute a verificação final. Ela entra como marina e ana e registra um produto `CHECK-` a cada vez:

```bash
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 0.5
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.5/tests tests
```

4. Vá um passo além do marco. Alguém apaga `warehouse_id=warehouse` de `reserved_units`, em `app/stock.py`. O que a Marina perceberia? Não mude o serviço. Acrescente o defeito a `tools/defects.json`, veja o que o juiz diz e só então escreva o teste.

Compare com a [resposta](../answers/README.pt-BR.md#avaliar-a-suíte). Para a ideia em geral, veja [avaliar a suíte com defeitos plantados](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m07/planted-defects/README.pt-BR.md).

## Resumo

Os testes julgam o código, e os defeitos plantados julgam os testes. Quando um defeito real escapar, primeiro acrescente-o à lista, veja que ninguém o percebe e depois escreva o teste. O seu Stockhouse está agora no marco 0.5.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar migrações](../testing-migrations/README.pt-BR.md)
