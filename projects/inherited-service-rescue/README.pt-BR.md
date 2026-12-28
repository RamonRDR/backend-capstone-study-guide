# Inherited Service Rescue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Assumir um serviço com defeitos, ordenar o trabalho por risco e entregá-lo estável.

**Nível:** Senior · **Tempo:** 9-14 horas · **Antes:** [Revisão básica de segurança](../../modules/m05/basic-security-review/README.pt-BR.md), [Fechar a versão 1.0.0](../../modules/m08/closing-version-one/README.pt-BR.md)

## Contexto

Outra equipe trabalhou no Stockhouse depois da versão 1.0 e foi embora. Ela acrescentou devoluções, uma lista de pessoas e uma busca por nome. Ninguém pode responder a perguntas sobre isso, e a Marina perdeu a paciência: "O estoque de lâmpadas cresceu depois de duas devoluções, e ninguém comprou nenhuma. A Ana registrou uma devolução, e as unidades nunca entraram. A lista de devoluções fica mais lenta a cada semana. A busca quebra com as lâmpadas O'Neill. E ontem a versão nova parou no meio da instalação, mas no computador da equipe funcionava."

Essas são as reclamações. Há pelo menos dez defeitos, e o pior não está na lista, porque ninguém o percebeu. A suíte passa inteira. O seu trabalho é descobrir o que está errado, decidir a ordem e entregar uma versão em que a Marina possa confiar, sem escrever tudo de novo.

## Requisitos

Primeiro vem o plano, e depois o comportamento que o serviço precisa ter:

1. Preencha `RESCUE.md` antes de mudar qualquer código. Cada defeito tem um lugar na ordem, quem perde com ele, se o dano pode ser desfeito e a evidência que você viu. Nenhum `TODO` fica no arquivo.

2. `POST /returns` recebe `sale`, `quantity`, `reason` (`damaged` ou `unwanted`) e uma `note` opcional. Qualquer pessoa que fez login pode usá-la. A resposta é 201 com `recorded` (sempre `true`), `id`, `sale`, `quantity` e `balance`, e a movimentação tem o motivo `return`.

3. Todas as devoluções de uma venda juntas nunca passam do que foi vendido, também quando duas chegam ao mesmo tempo. A recusa é 409, `/problems/not-enough-units`, com `available`. Uma venda que não existe é 404, `/problems/not-found`. Uma movimentação que não é venda, ou uma quantidade menor que 1, é 422, `/problems/invalid-request`.

4. Uma devolução que falha no meio não deixa nada para trás, e a resposta dela é um erro.

5. `GET /returns` responde com `items` (`id`, `sale`, `sku`, `quantity`, `reason`, `note`) e `next`, com a mais nova primeiro, e recebe `after` e `limit`, de 1 a 100. O número de consultas não cresce com a página.

6. `GET /people` é só para gerentes; qualquer outra pessoa recebe 403, `/problems/not-allowed`. Cada item tem `username`, `role` e `active`, e nada mais, na ordem de `username`.

7. `GET /products/search?name=` procura o texto exatamente como foi digitado, em qualquer parte do nome. Letras maiúsculas não fazem diferença, e nenhum caractere é especial.

8. Na loja, nenhum erro conta ao cliente o que aconteceu por dentro, nem com `STOCKHOUSE_DEBUG=1`. A `note` de um cliente nunca chega ao log.

9. As migrações funcionam em uma loja que já tem devoluções. As antigas recebem o motivo `not-recorded`.

10. Os seus testes estão em `tests/test_returns.py` e `tests/test_people.py`, e falham com o código da equipe anterior.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/inherited-service-rescue ../inherited-service-rescue
cd ../inherited-service-rescue
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA rescue"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Drescue"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Drescue"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/inherited-service-rescue ../inherited-service-rescue
```

A equipe anterior também mudou sete arquivos de `app/`. Compare a pasta com `stockhouse/1.0` antes de ler qualquer outra coisa, porque a diferença é a herança inteira. Depois use cada operação nova duas vezes: uma do jeito certo e outra como faria uma pessoa cansada. Esta é a instalação que parou, em escala pequena:

```bash
python call.py ana POST /returns sale=2 quantity=1 reason=unwanted
python -m alembic downgrade 0005
python -m alembic upgrade head
```

## O que o verificador vê

Ele tenta cada comportamento acima: devoluções em partes, duas ao mesmo tempo com a ordem decidida pelo teste, uma falha na segunda metade, uma busca com caracteres especiais, um erro com as configurações da loja e a migração com uma linha na tabela. Depois executa os seus testes e põe de volta o `app/returns.py` antigo para ver se eles percebem.

Do `RESCUE.md` ele só vê que não sobrou nenhum `TODO`. A ordem, os motivos e o que você faz hoje, antes de qualquer correção, são metade deste projeto, e só a rubrica os julga. Peça a outra pessoa que leia o plano e ataque a ordem.

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Ordem | A ordem das reclamações ou dos arquivos | Por gravidade, sem dizer quem perde | Pelo dano, pelo que não pode ser desfeito e pelo que bloqueia o resto |
| Evidência | "O código parece errado" | Alguns defeitos foram vistos acontecendo | Cada defeito tem uma requisição, uma consulta ou uma linha que o mostra |
| Hoje | Espera as correções | Fecha algo, sem dizer o que a loja faz enquanto isso | Para o dano em minutos, e a loja sabe como trabalhar até a entrega |
| Contenção | Tudo foi escrito de novo | Correções misturadas com mudanças de gosto | Mudanças pequenas, e uma lista do que fica com o motivo |
| Dados antigos | Ninguém os menciona | Diz que pode haver linhas erradas | Tem uma consulta para os candidatos e uma pessoa que decide |

## Extensões

1. A Marina pergunta: "As nossas senhas foram roubadas?" Escreva a resposta em cinco frases que ela entenda, sem prometer o que você não tem como saber.
2. A equipe anterior tinha uma suíte que passava. Que três regras de revisão teriam parado a maior parte desses defeitos?
3. Uma lâmpada danificada voltou, e hoje ela volta para as unidades que podem ser vendidas. Isso é um defeito? De quem é essa decisão?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Table Change without Data Loss](../table-change-without-data-loss/README.pt-BR.md) · [Próximo: Your Own Service](../your-own-service/README.pt-BR.md)
