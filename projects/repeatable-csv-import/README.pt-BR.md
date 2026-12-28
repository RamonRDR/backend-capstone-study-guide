# Repeatable CSV Import

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Importar um arquivo CSV que pode ser enviado de novo, com um relatório das linhas recusadas.

**Nível:** Mid-level · **Tempo:** 6-9 horas · **Antes:** [Repetição segura](../../modules/m04/safe-retries/README.pt-BR.md), [Testar com o PostgreSQL](../../modules/m06/testing-with-postgresql/README.pt-BR.md)

## Contexto

Quando o sistema para, a loja anota no papel, e depois alguém digita tudo de novo. A Marina achou um caminho mais curto: "A pessoa da contabilidade faz uma planilha com todos os papéis. O sistema consegue ler? Da última vez, com o programa antigo, a internet caiu no meio. Enviamos o arquivo de novo, e metade das compras ficou em dobro. E por favor não recuse 200 linhas porque 3 estão erradas. Me diga quais são as 3."

Há três problemas nessa mensagem: uma requisição repetida, um trabalho que para no meio e um arquivo escrito por uma pessoa. Você já conhece uma chave para uma requisição, de [Repetição segura](../../modules/m04/safe-retries/README.pt-BR.md). Um arquivo não é uma requisição só.

## Requisitos

1. `POST /imports` recebe um arquivo como corpo, com `Content-Type: text/csv`, em UTF-8. A primeira linha é exatamente `reference,sku,warehouse,reason,quantity`. Qualquer pessoa que fez login pode usá-lo.

2. Cada linha segue as regras de `POST /movements`, também a do gerente para uma correção, e vira uma movimentação com o seu autor. As linhas são registradas na ordem do arquivo. A `reference`, de 1 a 40 caracteres, é o número do papel.

3. Uma `reference` muda o estoque uma vez, não importa quem a envie nem quantas vezes, no mesmo arquivo ou em outro, também quando dois arquivos iguais chegam juntos. A mesma `reference` com outros valores é recusada como `/problems/key-reused`.

4. Uma linha errada nunca para as outras. A resposta é 200 com `accepted`, `repeated` e `refused`. Os dois primeiros são números. O último é uma lista com `line`, `reference`, `type` e `detail`. O cabeçalho é a linha 1, linhas vazias são puladas e contadas, `type` é o das recusas de sempre, e para um valor inválido `detail` diz o nome da coluna.

5. Uma linha recusada pode ser corrigida e enviada de novo com a mesma `reference`.

6. A `quantity` tem só dígitos, com um sinal de menos opcional. O número de colunas precisa estar certo. Nenhum valor tem quebra de linha, então uma linha quebrada, como uma com aspas esquecidas, recusa só a si mesma. A marca invisível que algumas planilhas escrevem no começo e as quebras de linha do Windows são aceitas.

7. O arquivo inteiro é recusado, e nada é registrado, quando ele tem outro cabeçalho ou outra codificação (422, `/problems/invalid-request`), mais de 256 KiB ou mais de 500 linhas com dados (413, `/problems/too-large`). As outras operações mantêm o limite de 16 KiB.

8. Os seus testes ficam em `tests/test_imports.py`. Um registro de decisão compara "tudo ou nada" com "linha por linha". Atualize `tests/test_layers.py`, `tests/test_access.py` e `contract.json`.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/repeatable-csv-import ../repeatable-csv-import
cd ../repeatable-csv-import
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA imports"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dimports"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dimports"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/repeatable-csv-import ../repeatable-csv-import
```

A pasta tem um arquivo pequeno com duas linhas erradas, [monday.csv](../../practice/m09/repeatable-csv-import/start/monday.csv). O `call.py` só envia JSON, então salve isto como `send_file.py` ao lado dele e use `python send_file.py ana monday.csv`:

```python
"""Send a CSV file as one of the sample people: python send_file.py ana monday.csv"""
import sys
import urllib.error
import urllib.request
from pathlib import Path

from call import log_in

request = urllib.request.Request("http://127.0.0.1:8000/imports", Path(sys.argv[2]).read_bytes(), method="POST")
request.add_header("Content-Type", "text/csv")
request.add_header("Authorization", "Bearer " + log_in(sys.argv[1]))
try:
    with urllib.request.urlopen(request) as response:
        print(response.status, response.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
```

No FastAPI, um parâmetro do tipo `bytes` com `Body(media_type="text/csv")` recebe o corpo como ele veio.

## O que o verificador vê

Ele envia arquivos bons, repetidos, maiores, corrigidos e quebrados, e compara o relatório e os saldos. Para dois arquivos iguais ao mesmo tempo, ele segura a linha do saldo até os dois estarem esperando, então eles sempre estão juntos no meio do trabalho. Depois executa os seus testes, os das camadas e os dos limites.

Ele não vê o que acontece quando a conexão cai no meio: você precisa raciocinar sobre isso, ou parar o serviço durante um arquivo longo e olhar a tabela. Também não lê o seu registro de decisão. Use a rubrica antes da [solução](solution/README.pt-BR.md).

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Repetição | O hash do arquivo é comparado | Cada linha tem uma identidade, procurada antes da inserção | A tabela decide, na transação da movimentação |
| Decisão | "Linha por linha, porque a Marina pediu" | As duas formas, sem o que cada uma bloqueia | O que sobra depois de uma falha em cada forma, e quais bloqueios duram quanto |
| Relatório | Um número de erros | Linhas e motivos com palavras técnicas | Quem fez a planilha consegue corrigi-la sem ajuda |
| Separação | A rota lê, decide e grava | As partes estão separadas, e uma regra foi copiada | O arquivo, a regra e o banco estão separados, e a movimentação tem um caminho só |

## Extensões

1. A Marina quer ver o relatório **antes** de qualquer registro. Acrescente um ensaio. O que ele não consegue prometer?
2. Um dia o arquivo tem 50.000 linhas. O que quebra primeiro, e o que você muda?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Expiring Reservations](../expiring-reservations/README.pt-BR.md) · [Próximo: Table Change without Data Loss](../table-change-without-data-loss/README.pt-BR.md)
