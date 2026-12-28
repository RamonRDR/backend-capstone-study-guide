# Configuração por ambiente

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Executar a mesma imagem em dois ambientes e pará-la quando falta uma configuração

## Pré-requisitos

[Tudo com um comando](../everything-with-one-command/README.pt-BR.md), com tudo em commits e o ambiente ativo. As configurações e a atividade só precisam de Python. O ensaio da loja precisa do Docker: sem ele, leia a saída.

## Conceitos

A sua prática usa uma senha pública e duas pessoas de exemplo cuja senha também é pública. Aqui elas são boas. Na loja, qualquer uma delas abriria o estoque para quem leu o seu repositório.

Duas imagens, uma para cada lugar, não ajudariam: o que você testou não seria o que roda. Então a imagem é uma só, e as configurações mudam. A pergunta é o que acontece no dia em que alguém **esquece** uma configuração:

| Desenho | Alguém esquece | Resultado |
|---|---|---|
| Uma configuração liga a proteção na loja | A loja fica aberta | Ninguém percebe |
| Uma configuração desliga a proteção para a prática | A prática não inicia | Uma mensagem diz o que fazer |

Escolha o segundo: o lado rigoroso é o padrão. O custo é mais uma variável para todos que praticam. O endereço, que leva uma senha, também pode vir de um arquivo, porque as variáveis de um container aparecem no `docker inspect`.

## Exemplos

Copie os testes e veja-os falhar. O seu teste dos espaços, do M00, estava no fim deste arquivo: coloque-o de volta.

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_settings.py tests/
python -m pytest -q tests/test_settings.py
```

Em `app/settings.py`, traga do marco as constantes, o `import Path` e a função `read_address`, e mantenha nela o seu `.strip()`, depois de `environment.get(DATABASE_URL, "")`. Depois digite a decisão:

```python
# In Settings, below database_url:
    practice: bool = False


# The body of load_settings:
    kind = environment.get(ENVIRONMENT, SHOP)
    if kind not in (PRACTICE, SHOP):
        raise RuntimeError(f"{ENVIRONMENT} must be {PRACTICE} or {SHOP}")
    url = read_address(environment)
    if not url.startswith(PREFIX):
        raise RuntimeError(f"{DATABASE_URL} must be set and start with {PREFIX}")
    if kind == SHOP and PUBLIC_PASSWORD in url:
        raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                           f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
    return Settings(database_url=url, practice=kind == PRACTICE)
```

Os dados de exemplo também precisam recusar a loja. Copie o resto e execute o seed:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/app/seed.py app/
cp ../backend-capstone-study-guide/stockhouse/0.6/.gitignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.shop.yaml .
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/new_secrets.py tools/
python -m app.seed
```

Ele para: você é a primeira pessoa que esqueceu. De agora em diante, cada terminal precisa desta variável ao lado do endereço. No Bash:

```bash
export STOCKHOUSE_ENVIRONMENT=practice
```

No PowerShell:

```powershell
$env:STOCKHOUSE_ENVIRONMENT = "practice"
```

Execute todos os testes. Depois ensaie a loja com a imagem que você já tem, chamada `dev`. No Bash, primeiro execute `export STOCKHOUSE_VERSION=dev`, e no PowerShell `$env:STOCKHOUSE_VERSION = "dev"`:

```bash
docker compose up --build --detach --wait
python tools/new_secrets.py
docker compose --file compose.shop.yaml up --detach --wait
docker inspect stockhouse-api-1 stockhouse-shop-api-1 --format "{{.Image}} {{.Config.Env}}"
docker compose --file compose.shop.yaml exec api python -m app.seed
```

## Resultados esperados

Executado no Linux com Docker. O erro do seed e os dois containers, encurtados:

```text
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine

sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL=postgresql+psycopg://stockhouse:practice-only@database:5432/stockhouse STOCKHOUSE_ENVIRONMENT=practice ...]
sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL_FILE=/run/secrets/database_url ...]

The sample people have a public password. Load them only with STOCKHOUSE_ENVIRONMENT=practice.
```

A imagem é a mesma nas duas linhas. Na loja, o `docker inspect` mostra onde está o segredo, e não o segredo. A loja responde na porta 8080.

## Erros comuns

Definir `practice` na loja "porque a mensagem mandou": a mensagem diz **on your own machine** (na sua própria máquina). Escrever `if kind != "production"`: um erro de digitação vira então o lado aberto. "Permission denied" no Linux: os arquivos de `secrets` precisam ser legíveis para o usuário 10001 do container. Mostrar o endereço no erro: ele tem a senha.

## Segurança

Confira que o `git status` não lista `secrets`. O arquivo protege do Git e do `docker inspect`, mas não de alguém que controla a máquina ou consegue executar comandos no container. Isto é um ensaio: fala HTTP, só com a sua máquina.

## Atividade guiada

1. Para cada linha, preveja: o serviço inicia, ou qual configuração a mensagem cita? `PUBLIC` é um endereço com `practice-only`, e `OTHER` tem outra senha. Salve como `try_settings.py` e execute.

```python
from app.settings import load_settings

PUBLIC = "postgresql+psycopg://stockhouse:practice-only@localhost/stockhouse"
OTHER = "postgresql+psycopg://stockhouse:k7Vq-example@localhost/stockhouse"

for number, environment in enumerate([
    {"STOCKHOUSE_DATABASE_URL": PUBLIC, "STOCKHOUSE_ENVIRONMENT": "practice"},
    {"STOCKHOUSE_DATABASE_URL": PUBLIC},
    {"STOCKHOUSE_DATABASE_URL": OTHER},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_ENVIRONMENT": "production"},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_DATABASE_URL_FILE": "secrets/database_url"},
    {"STOCKHOUSE_DATABASE_URL": OTHER.replace("k7Vq-example", "123456")},
], start=1):
    try:
        print(number, "starts:", load_settings(environment))
    except RuntimeError as error:
        print(number, "stops:", error)
```

2. Qual dos resultados incomoda, e o que você faria a respeito?
3. A loja está no ar. Alguém apaga a pasta `secrets` e executa `new_secrets.py` de novo. Preveja o que acontece no próximo início e por que a ferramenta se recusa a trocar os arquivos. Com o Docker, execute `docker compose --file compose.shop.yaml down` e tente.
4. Escreva a decisão 0009 com as suas palavras e, em `docs/security.md`, passe a linha das pessoas de exemplo de aberto para protegido.

Remova o ensaio com `docker compose --file compose.shop.yaml down --volumes`, apague `secrets` e `try_settings.py` e faça o commit. Tire também `STOCKHOUSE_VERSION` do terminal, ou ela vai valer mais que qualquer `.env`: `unset STOCKHOUSE_VERSION` no Bash, `Remove-Item Env:STOCKHOUSE_VERSION` no PowerShell. Compare com a [resposta](../answers/README.pt-BR.md#configuração-por-ambiente).

## Resumo

Uma imagem, configurações diferentes. Decida o que acontece quando alguém esquece, escolha o lado rigoroso, pare no início e cite a configuração sem mostrar o valor.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Tudo com um comando](../everything-with-one-command/README.pt-BR.md) · [Próxima: Quando migrar](../when-to-migrate/README.pt-BR.md)
