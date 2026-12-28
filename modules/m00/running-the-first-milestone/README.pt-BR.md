# Executar o primeiro marco

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Executar o Stockhouse 0.1 e diferenciar um serviço no ar de um serviço pronto

## Pré-requisitos

[Preparar o ambiente](../preparing-the-environment/README.pt-BR.md), com os nove testes passando.

## Conceitos

"O serviço está funcionando?" são duas perguntas, e o Stockhouse responde a cada uma em um endereço próprio:

- `GET /health` pergunta "você está no ar?". O processo responde sozinho, sem perguntar a mais ninguém.
- `GET /ready` pergunta "você consegue trabalhar agora?". O serviço pergunta antes ao PostgreSQL e responde 200 ou 503.

A diferença decide o que fazer. Um serviço que não está no ar precisa ser iniciado de novo. Um serviço no ar que não está pronto deve ficar como está, enquanto alguém olha o banco. Reiniciar o serviço não traria o banco de volta.

## Exemplos

Na pasta `my-stockhouse`, com o ambiente ativo e o endereço definido, inicie o serviço:

```bash
python -m uvicorn app.main:create_app --factory
```

`--factory` diz que `create_app` é uma função que monta a aplicação. O terminal fica ocupado, então abra outro na mesma pasta. No PowerShell, escreva `curl.exe` no lugar de `curl`:

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
```

O guia também tem um verificador. Ele envia requisições ao seu serviço, como um cliente faz, e nunca lê o seu código. Use com a sua versão de cada marco:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.1
```

Agora pare o banco, deixe o serviço rodando e pergunte de novo. Sem o Docker, não pare o seu PostgreSQL. Em vez disso, pare o serviço com Ctrl+C e inicie com a porta 1 no endereço, onde nada escuta:

```bash
docker compose stop
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
python ../backend-capstone-study-guide/practice/check.py 0.1 --database-stopped
docker compose start --wait
```

## Resultados esperados

Com o banco rodando, `/health` e `/ready` respondem 200, e os corpos são:

```text
{"status":"ok","version":"0.1.0"}
{"status":"ready"}
```

Com o banco parado, `/health` continua respondendo 200 com o mesmo corpo, e `/ready` responde 503:

```text
{"status":"database unavailable"}
```

O verificador informa, nesta ordem:

```text
Milestone 0.1, database running: 0 problem(s).
Milestone 0.1, database stopped: 0 problem(s).
```

Depois do `docker compose start`, `/ready` volta a responder 200, e ninguém mexeu no serviço. Tudo isso foi executado no Linux com o Docker. O CI também para e inicia o banco no Ubuntu e no Windows.

## Erros comuns

"No module named 'app'": você não está na pasta `my-stockhouse`. "Address already in use": outra cópia está rodando. Pare essa cópia, ou acrescente `--port 9000` ao comando e `--url http://127.0.0.1:9000` ao verificador. "No answer" do verificador: o serviço não está rodando naquele endereço. Ler o 503 de `/ready` como defeito: com o banco parado, essa é a resposta certa.

## Segurança

Repare no que as respostas não dizem: nenhum endereço, nenhum usuário, nenhum texto de erro do PostgreSQL. Uma verificação de saúde costuma ficar aberta a qualquer um, então deve dizer só o que todos podem saber. O verificador só aceita endereços da sua própria máquina.

## Atividade guiada

Uma pessoa da equipe diz: "perguntar ao banco a cada `/ready` é desperdício, então fiz ele sempre responder que está pronto". Experimente na sua cópia. Em `app/main.py`, troque a linha `if is_ready(request.app.state.engine):` por `if True:` e inicie o serviço de novo.

1. Escreva o que o verificador vai dizer com o banco rodando e com ele parado. Depois execute os dois.
2. Inicie o banco e execute os testes do marco. Qual deles falha, e como ele funciona sem parar o seu banco?
3. O que você responderia a essa pessoa?

Desfaça a mudança e compare com a [resposta](../answers/README.pt-BR.md#executar-o-primeiro-marco).

## Resumo

No ar significa que o processo responde. Pronto significa que ele consegue trabalhar agora. Teste os dois estados do banco, porque um `/ready` errado parece perfeito enquanto tudo está bem.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Preparar o ambiente](../preparing-the-environment/README.pt-BR.md) · [Próxima: Seu ritmo de trabalho](../working-rhythm/README.pt-BR.md)
