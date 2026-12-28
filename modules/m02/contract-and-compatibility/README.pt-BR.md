# Contrato e compatibilidade

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar uma mudança compatível de uma que quebra o contrato e escolher onde fica a versão

## Pré-requisitos

[Um só formato de erro](../one-error-format/README.pt-BR.md), com operações e erros no seu `docs/api.md`, e o serviço rodando.

## Conceitos

Um contrato é tudo de que um cliente pode depender: endereços, métodos, campos, status e o que eles significam. Você muda o seu código em um commit. Não consegue mudar o programa de outra pessoa, e às vezes nem sabe que ele existe.

Para classificar uma mudança, imagine um cliente escrito no mês passado em que ninguém vai mexer. Ele continua funcionando?

| Compatível | Quebra o contrato |
|---|---|
| Uma operação nova | Remover ou renomear uma operação ou um campo |
| Um campo novo e opcional na requisição | Um campo novo e obrigatório na requisição |
| Um campo novo na resposta | O mesmo campo ou status com outro significado |

A primeira coluna tem uma condição: os clientes precisam ignorar o que não conhecem. Escreva isso no contrato, porque é um dever do outro lado.

Onde fica a versão? A versão do serviço, como `0.1.0`, diz que código está rodando. Antes da 1.0, o [Semantic Versioning](https://semver.org/) diz que qualquer coisa pode mudar, então uma mudança que quebra só precisa de uma linha clara no changelog. Depois da 1.0, o Stockhouse mantém os endereços antigos e coloca o contrato novo ao lado, em `/v2`. Não há `/v1` nos primeiros endereços, porque eles podem ficar como estão quando o `/v2` chegar. O preço do `/v2` é real, porque dois contratos precisam funcionar e ser testados ao mesmo tempo. Outros lugares para a versão estão em [estratégias de versionamento de API](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m09/versioning-strategies/README.pt-BR.md), que é opcional.

## Exemplos

O seu `docs/api.md` é um plano. O contrato da versão que está rodando fica em `/openapi.json`, que o FastAPI escreve a partir do seu código. Salve isto como `operations.py` em `my-stockhouse` e execute com o serviço iniciado:

```python
import json
import urllib.request

contract = json.load(urllib.request.urlopen("http://127.0.0.1:8000/openapi.json"))
print("version", contract["info"]["version"])
for path, methods in contract["paths"].items():
    for method, operation in methods.items():
        print(method.upper(), path, *sorted(operation["responses"]))
```

```bash
python operations.py
```

## Resultados esperados

```text
version 0.1.0
GET /health 200
GET /ready 200 503
```

Isto foi executado no Linux com o PostgreSQL 17 no Docker. Duas das dez operações planejadas existem, com os status planejados. As outras oito são promessas, então o plano precisa de uma coluna que diga desde quando cada uma funciona: 0.1 para essas duas e 0.3 para as outras. Uma página que mistura promessas e fatos faz alguém chamar uma rota que não existe. Acrescente a coluna e apague `operations.py` ou deixe-o fora do commit.

## Erros comuns

Olhar só para os nomes: um campo com o mesmo nome e outro significado quebra o cliente em silêncio, e esse é o pior caso. Criar um `/v2` para cada mudança pequena: logo você mantém cinco contratos. Dizer "ninguém usa esse campo" sem ter como saber.

## Segurança

Às vezes a segurança precisa quebrar o contrato. A partir do 0.4, operações que eram abertas vão perguntar quem está chamando e responder 401 sem login. Isso quebra o contrato, e é certo fazer antes da 1.0 e avisar. Até lá, o serviço deve ficar só na sua máquina.

## Atividade guiada

O Stockhouse 1.0 está em uso, e um cliente escrito no mês passado não vai mudar. Classifique cada mudança como compatível ou como quebra, e dê o motivo:

1. `GET /products` também devolve o campo `unit`.
2. `POST /movements` aceita um campo opcional `note`.
3. No mês seguinte, `note` passa a ser obrigatório.
4. `GET /products/{sku}/movements`, que devolvia o histórico inteiro, agora devolve só as últimas 50 linhas.
5. Uma saída de um depósito que está em contagem recebe um 409 com um `type` novo, `/problems/warehouse-closed`.

Depois escreva a seção "Compatibilidade" do seu `docs/api.md`, em no máximo seis frases, e diga como você entregaria a mudança 3. Compare com a [resposta](../answers/README.pt-BR.md#contrato-e-compatibilidade).

## Resumo

Teste cada mudança contra um cliente que nunca será atualizado. Acrescentar costuma ser seguro; remover, exigir ou mudar um significado, não. Decida a regra antes de o primeiro cliente chegar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um só formato de erro](../one-error-format/README.pt-BR.md) · [Próxima: Revisar o desenho](../reviewing-the-design/README.pt-BR.md)
