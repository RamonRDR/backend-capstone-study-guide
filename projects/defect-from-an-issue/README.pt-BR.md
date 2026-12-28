# Defect from an Issue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Corrigir um defeito a partir só da issue de um usuário e deixar um teste de regressão.

**Nível:** Junior · **Tempo:** 2-3 horas · **Antes:** [De uma issue à correção](../../modules/m08/from-issue-to-fix/README.pt-BR.md)

## Contexto

Bruno vende no depósito Sul. Hoje de manhã ele abriu uma issue:

```text
#31 The system eats our switches. URGENT

We have 8 switches in South, I counted them twice. The screen says 8 and
only 3 available. Nobody in South set anything aside, we do not even have
a paper for it. A customer wanted 6, so I said no and they went away.

Then Ana told me to try anyway. I sold the 8 at once AND IT WORKED. So the
sale does not look at what is set aside any more, and anyone can sell units
that are promised to someone. Please stop the sales until this is repaired!

After that the screen said MINUS 5 available. Minus five switches??

In North the numbers are always right.
```

A Marina pergunta duas coisas: "Preciso parar as vendas agora?" e "O que eu digo aos clientes que foram embora?". Não há nenhuma outra informação. A suíte inteira do projeto passa.

## Requisitos

1. Antes de abrir o código, escreva em um arquivo `issue-31.md` o que o Bruno viu, o que ele supôs e o que você ainda gostaria de perguntar.
2. Repita a falha em um esquema seu, com o menor número de requisições. A issue deixa de fora um fato de que você precisa. Anote-o quando o encontrar.
3. Acrescente um teste de regressão a `tests/test_catalog.py`. Ele falha com o código do início, pelo motivo da issue, e passa com a correção.
4. Corrija a causa, com a menor mudança. Em cada depósito, o que a tela mostra como disponível é exatamente o que uma venda aceita, até a última unidade.
5. Decida se o defeito deixou linhas erradas para trás e prove a sua resposta com uma consulta.
6. Termine o `issue-31.md` com o texto do pull request, uma resposta ao Bruno e uma à Marina, cada uma com no máximo quatro frases.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/defect-from-an-issue ../defect-from-an-issue
cd ../defect-from-an-issue
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA issue31"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dissue31"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dissue31"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/defect-from-an-issue ../defect-from-an-issue
```

Vários arquivos de `app/` começam com uma linha que diz que o projeto tem um defeito de propósito. A linha está ali por segurança e não é uma pista. Não compare a pasta com o marco: em um trabalho real não existe uma cópia certa para consultar.

## O que o verificador vê

Ele compara a tela com a venda nos dois depósitos, com reservas em um, no outro e nos dois, e com um produto que nunca chegou ao Sul. Depois executa `tests/test_catalog.py` com a sua correção, e mais uma vez com o defeito de volta. Na segunda execução, alguma coisa precisa falhar.

Ele não lê o `issue-31.md`, e esse arquivo é metade do trabalho. Peça a alguém que não programa para ler a sua resposta ao Bruno. Depois use a rubrica, e só então a [solução](solution/README.pt-BR.md).

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Leitura | O palpite virou a tarefa | Fatos e palpites separados depois da correção | Separados antes, com o fato que falta escrito |
| Teste | Foi escrito depois da correção | Falha, com unidades em um só depósito | Falha pelo motivo da issue, com unidades e reservas nos dois |
| Correção | Esconde o número negativo | Corrige a causa e traz outras mudanças | Só a causa, em um lugar |
| Respostas | "Foi corrigido" | Certas, com palavras técnicas | O Bruno sabe em que pode confiar agora, e a Marina tem uma decisão sobre as vendas |

## Extensões

1. A suíte tinha 204 testes, e nenhum percebeu. Por quê? Procure o teste que chegou mais perto.
2. Duas consultas calculam "disponível": uma para a tela e outra para a venda. Como você evitaria que elas discordassem de novo?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Low Stock Report](../low-stock-report/README.pt-BR.md) · [Próximo: Expiring Reservations](../expiring-reservations/README.pt-BR.md)
