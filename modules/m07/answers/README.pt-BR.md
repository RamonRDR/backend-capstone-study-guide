# M07: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Uma imagem para o Stockhouse

1. Com o `.dockerignore`, aparecem os mesmos quatro nomes: a lista continua decidindo, e `COPY . .` só consegue copiar o que passou. Sem ele, tudo entra:

```text
.env
.git
.gitignore
.venv
Dockerfile
alembic.ini
app
call.py
...
```

`docker run --rm stockhouse:lab cat .env` imprime a senha inventada. Aqui a imagem também cresceu de 261 para 350 MB. As duas proteções são independentes: citar cada pasta no `COPY` protege enquanto ninguém muda o `Dockerfile`, e o `.dockerignore` protege quando alguém muda.

2. Uma camada só é reaproveitada enquanto tudo antes dela é igual. Na ordem trocada, o comentário vem antes dos pacotes, então eles são instalados de novo: 10 s aqui. Na ordem original, só `COPY app app` é executado de novo, e a construção levou 1 s. Os tempos variam, e a diferença é paga a cada mudança pequena.

3. Você ganha correções sem trabalho, no dia de alguma construção. Perde a resposta para "o que mudou?": o mesmo commit dá imagens diferentes, e um problema novo pode chegar sem nenhuma linha no histórico. Com o digest, a correção é um commit, com os testes dele. O preço é que alguém precisa se lembrar, então escreva no plano quem olha e com que frequência.

[Voltar para a aula](../an-image-for-stockhouse/README.pt-BR.md)

## Tudo com um comando

1. Os dois são recusados:

```text
touch: cannot touch '/srv/stockhouse/x': Read-only file system
touch: cannot touch '/tmp/x': Read-only file system
```

O primeiro seria recusado também sem o `read_only`, porque o usuário 10001 não é dono da pasta. Se o serviço precisasse de um arquivo, abra um lugar para ele: `tmpfs` para algo temporário ou um volume para algo que precisa ficar. Não remova a proteção de todo o resto.

2. O `migrate` falha, e o `api` nunca inicia:

```text
connection to server at "127.0.0.1", port 5432 failed: Connection refused

stockhouse-clean-api-1        Created
stockhouse-clean-database-1   Up 4 seconds (healthy)
stockhouse-clean-migrate-1    Exited (1) Less than a second ago
```

Dentro de um container, `127.0.0.1` é o próprio container. O outro serviço é alcançado pelo nome. O status já diz onde olhar: o primeiro que não deu certo, com `docker compose logs migrate`.

3. Funcionou seis vezes em seis aqui, então você provavelmente não viu diferença. Não aceite. `service_started` só diz que o processo começou. O PostgreSQL ficou pronto antes de o Alembic perguntar, por sorte dos tempos desta máquina. Em um disco mais lento, a ordem pode ser a outra, e a falha apareceria no primeiro dia de outra pessoa. É a mesma armadilha das threads do M06: um resultado que depende de quem é mais rápido.

[Voltar para a aula](../everything-with-one-command/README.pt-BR.md)

## Configuração por ambiente

1. Executado no Linux:

```text
1 starts: Settings(practice=True)
2 stops: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
3 starts: Settings(practice=False)
4 stops: STOCKHOUSE_ENVIRONMENT must be practice or shop
5 stops: Set STOCKHOUSE_DATABASE_URL or STOCKHOUSE_DATABASE_URL_FILE, and not both
6 starts: Settings(practice=False)
```

Na linha 5, o serviço poderia escolher um dos dois. Ele se recusa, porque quem definiu os dois tem uma ideia errada de qual é usado.

2. O último: `123456` passa. A verificação só conhece uma senha ruim, a pública, e não diz nada sobre as outras. Uma lista de senhas ruins nunca acabaria. A resposta melhor é nenhuma pessoa escolher a senha: `new_secrets.py` cria uma aleatória. Escreva esse limite nas consequências da decisão.

3. O banco guarda a senha do primeiro início, no volume dele. O arquivo novo deixa o serviço do lado de fora, e o `migrate` falha:

```text
FATAL:  password authentication failed for user "stockhouse"
```

É por isso que a ferramenta se recusa e que a pasta precisa de uma cópia segura. Para trocar a senha de verdade, troque primeiro no PostgreSQL, com `ALTER ROLE`, e depois nos arquivos.

4. Uma boa página tem as três opções (duas imagens, uma configuração que protege, uma configuração que abre), diz o que acontece em cada uma quando alguém esquece e admite que a verificação só conhece uma senha.

[Voltar para a aula](../configuration-per-environment/README.pt-BR.md)

## Quando migrar

1. Com o bloqueio, os sete testes passam em 2 s aqui. Sem ele, um falha depois dos 20 segundos que espera:

```text
E       AssertionError: nobody waited for the lock
FAILED tests/test_migrations.py::test_two_versions_that_start_together_migrate_one_at_a_time
1 failed, 6 passed in 21.27s
```

O teste faz o papel da primeira cópia: segura o bloqueio e espera até o PostgreSQL dizer que a migração está bloqueada. É a técnica de [Testar pedidos simultâneos](../../m06/testing-simultaneous-requests/README.pt-BR.md), então ele falha sempre, e não uma vez em três.

2. A migração falha igual nos dois, porque `Cable, 10 metres` tem 16 caracteres:

```text
psycopg.errors.CheckViolation: check constraint "products_short_name" of relation "products" is violated by some row
```

| Jeito | `migrate` | `/ready` depois |
|---|---|---|
| A | Falhou | 200: a versão antiga nunca parou |
| B | Falhou | Sem resposta: o container antigo já tinha sido substituído, e o novo não iniciou |

No jeito B ninguém vende até alguém agir. O banco está a salvo nos dois: a migração rodou em uma transação, e a versão continua sendo 0004.

3. Um exemplo, encurtado: "A migração é um passo da entrega, com a mesma imagem. Recusamos a pessoa, que esquece, e o início do serviço, porque cada cópia tenta. Na prática, um comando basta. Na loja, executamos `migrate` primeiro e depois `up`, para que uma migração recusada não pare as vendas. Para isso, a versão antiga precisa funcionar com as tabelas novas, então cada migração só acrescenta, e o que é removido espera uma versão posterior."

Uma boa página diz quem executa, o que acontece quando falha, a condição que o M03 ensinou sobre duas versões vizinhas e o que o bloqueio não protege.

[Voltar para a aula](../when-to-migrate/README.pt-BR.md)

## O pipeline do projeto

1. O passo 2, `alembic check`. A cópia limpa tem o modelo, mas não a migração:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('unit', String(length=20), table=<products>))]
```

Dois testes também falhariam, mas o primeiro passo vermelho já diz o que falta. Nenhum comando na máquina daquela pessoa conseguiria ver isso, porque o arquivo estava lá.

2. Só o passo 4. Todos os testes passam, porque `httpx2` está no `dev.txt`. A imagem instala o `runtime.txt`, e o `api` para:

```text
ModuleNotFoundError: No module named 'httpx2'
```

3. O último comando, que imprime 0 no lugar de 10001. O serviço inicia e responde 200, então sem essa verificação ninguém perceberia.

4. Nenhum. A suíte passou de 14 para 20 s aqui, e um pipeline verde não mostra isso. Ninguém pediu um número de segundos nos requisitos, então nada o confere. Se a Marina pedir um, ele vira um requisito e depois um passo. Não acrescente um limite de tempo só porque é possível: em uma máquina compartilhada, ele falharia por sorte.

5. Aqui o juiz levou 50 s, contra 15 s da suíte. O marco o executa quando a suíte muda e antes de uma entrega. Ele julga os testes, não a mudança, então uma mudança normal não aprende nada com ele. "A cada mudança" também é defensável enquanto um minuto não incomoda ninguém. "Nunca" não é: um juiz que ninguém executa é só um arquivo.

[Voltar para a aula](../the-project-pipeline/README.pt-BR.md)

## Do commit à versão

1. O passo "The version is the same everywhere" voltou ao `pipeline.yml`. `python -m pytest -q` passa, com sete testes a mais, os de `test_version.py`.

2. Só o primeiro passa. Na mesma ordem:

```text
0.6.0
app/__init__.py says 0.6.0, and the tag says 0.6.0, without the v
app/__init__.py says 0.6.0, and the tag says 0.6
app/__init__.py says 0.6.0, and the tag says 0.5.0
```

`release.yml` inicia com tags como `v0.6`, e este passo o para antes de existir qualquer imagem. O nome `0.6.0` nem chega a iniciá-lo, porque o workflow espera um `v`.

3. Os três primeiros entram, porque alguém vai usá-los ou encontrá-los. O bloqueio entra como resultado, e não como técnica: "Várias cópias podem iniciar as migrações juntas: elas rodam uma de cada vez". O pipeline e o nome de um teste ficam de fora: ninguém fora da equipe os vê, e o histórico do Git os tem. A entrada completa do guia está em [CHANGELOG.md](../../../stockhouse/0.6/CHANGELOG.md).

Uma boa entrada começa pelo que obriga alguém a agir, não usa nome de função e diz "nenhuma operação da API mudou" quando isso é verdade.

4. "Ninguém viu" não pode ser conferido. Quem já tem a imagem fica com a antiga, com o mesmo nome, e então duas coisas diferentes respondem `0.6.0` em `/health`. Entregue a 0.6.1, com uma linha que diz o que estava errado. O erro fica visível por uma hora, e a confusão duraria muito mais.

[Voltar para a aula](../from-commit-to-version/README.pt-BR.md)

## Voltar uma versão

1. Não. O passo `migrate` da imagem antiga não conhece o número que o banco tem, e o `api` espera o sucesso dele:

```text
FAILED: Can't locate revision identified by '0005'
service "migrate" didn't complete successfully: exit 255
```

Essa é uma boa descoberta para um dia calmo. A volta do exemplo funcionou com o comando de sempre só porque a 0.5 e a 0.6 têm as mesmas migrações.

2. O serviço inicia, e `/ready` diz `ready`: todas as colunas estão lá. A lista de produtos funciona. A reserva não:

```text
{"status":"ready"}
500 {"type":"/problems/internal","title":"The service failed","status":500,"detail":"The failure was recorded. Trying again may not help."}
```

A versão 0.6 promete três estados no contrato, e o FastAPI se recusa a enviar um quarto. Nenhuma tabela está errada. Uma **linha** fechou a volta, e só para as requisições que tocam nela.

3. O PostgreSQL recusa, e o banco continua na 0005:

```text
psycopg.errors.CheckViolation: check constraint "reservations_known_state" of relation "reservations" is violated by some row
```

Alguém precisa primeiro traduzir as linhas, e então o caminho se abre:

```bash
python tools/sql.py "UPDATE reservations SET state = 'released' WHERE state = 'expired'"
python -m alembic downgrade 0004
```

As unidades ficam certas nos dois casos, porque nenhum dos dois estados separa nada. O que se perde, para sempre, é a diferença entre "alguém liberou" e "ninguém veio". Essa é uma pergunta para a Marina, não só para você. Compare com a transferência do M06: lá não existia tradução honesta.

4. Se o defeito da 0.7 para as vendas, volte só no código, com `--no-deps`: as vendas voltam, e algumas reservas respondem 500 até a correção. Se o defeito é pequeno, siga em frente com a 0.7.1. Voltar no banco é a última escolha. Para manter o caminho aberto, use duas entregas, como o M03 fez com uma coluna: a 0.7 aprende a **ler** `expired` e ninguém escreve isso ainda; a 0.8 começa a escrever. Então a 0.8 pode voltar para a 0.7.

5. Um exemplo:

| De | Para | É possível? |
|---|---|---|
| 0.6 | 0.5 | Sim, com o comando de sempre: mesmas migrações. A senha pública volta a ser aceita |
| 0.6 | 0.3 | Iniciaria, sem nenhum login. Não faça isso |
| Uma versão com migração nova | A anterior a ela | Só se ela lê as linhas novas, e com `--no-deps api` |

Uma boa seção cita o comando, diz o que se perde em cada linha e tem uma linha que diz não.

[Voltar para a aula](../going-back/README.pt-BR.md)

## Prova em uma máquina limpa

1. e 3. Um README que passa, para o caminho com o Docker. É curto, e cada comando tem o que aparece depois dele:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

## Start it

You need Docker with Compose.

    docker compose up --build --detach --wait
    docker compose run --rm api python -m app.seed

The second command says `7 movements added.` Open http://127.0.0.1:8000/docs. In `POST /login`, send the
user `marina` with the password `practice-only`, which is public and only for practice. Copy the `token` to
the button Authorize, and try `GET /products`: it answers three products, with 25 lamps.

## Run the tests

You need Python 3.12 or later. In a new environment, install `requirements/dev.txt` with `--require-hashes`.
Set `STOCKHOUSE_ENVIRONMENT` to `practice` and `STOCKHOUSE_DATABASE_URL` to
`postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse`. Then: `python -m pytest`

## Stop it

`docker compose down` keeps the data. With `--volumes`, it deletes the practice database.
```

Estas são as paradas encontradas aqui com a primeira versão e as que vêm depois se você executa os testes:

| Passo | O que aconteceu | O que faltava |
|---|---|---|
| Entrar | 401 | Os dados de exemplo |
| `python -m pytest` | `STOCKHOUSE_DATABASE_URL must be set`, em mais de cem testes | O endereço |
| O mesmo, com o endereço | `The password in STOCKHOUSE_DATABASE_URL is public` | `STOCKHOUSE_ENVIRONMENT` |

Sem o Docker, "Start it" tem mais passos: criar o usuário e o banco, criar o ambiente, instalar, definir as duas variáveis, `python -m alembic upgrade head`, `python -m app.seed` e `python -m uvicorn app.main:create_app --factory`. O passo mais fácil de esquecer é a migração, e `/ready` responde `database not migrated`.

A sua lista é boa se tem pelo menos uma parada que surpreendeu você, se cada parada virou uma linha do README e não um conserto no clone, e se a última rodada não teve nenhuma. Uma lista vazia na primeira rodada costuma significar que você ajudou com o que sabe.

4. e 5. Aqui, no Linux com PostgreSQL 17 em Docker, com quatro núcleos e um juiz de 75 s:

```text
Milestone 0.6, database running: 0 problem(s).
189 passed in 15.43s
14 of 14 defects caught.
0.6.0
```

Os seus números de testes e de defeitos são um pouco maiores se você manteve o que acrescentou. A comparação de `app` só cita `settings.py`, com o `.strip()` do M00, além das pastas `__pycache__`. O M08 volta a este README para quem vai cuidar do serviço, e não só iniciá-lo.

[Voltar para a aula](../a-clean-machine/README.pt-BR.md)
