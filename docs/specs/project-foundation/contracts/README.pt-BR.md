# Contratos preliminares

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Versão 0.1.0. Nenhuma integração está ativa.

## Manifesto do currículo

O [manifesto](../../../../curriculum/manifest.json) é o inventário planejado, conferido com o seu [schema](../../../../schemas/curriculum-manifest.schema.json).

- Os IDs das entradas seguem `mNN.semantic-slug` e não mudam com títulos ou traduções.
- A ordem é a de navegação. Os pré-requisitos só apontam para módulos e entradas anteriores, então ciclos são impossíveis.
- Títulos e objetivos existem em `en`, `pt-BR` e `es`, com o mesmo número de objetivos.
- Um caminho planejado ainda não pode existir. Uma entrada publicada precisa dos três arquivos, e uma aula publicada também precisa da estrutura fixa de seções.

## Referência

Doze categorias, com 100 registros no total. Os campos de cada registro são definidos no Sprint 5.

## Stockhouse

O [Stockhouse](../../../../stockhouse/0.1/app/main.py) 0.1 lê `STOCKHOUSE_DATABASE_URL`, que deve começar com `postgresql+psycopg://`; sem ela o serviço não inicia, e o erro nunca mostra o valor. `GET /health` devolve 200 e a versão enquanto o processo está vivo. `GET /ready` devolve 200 quando o PostgreSQL responde e 503 quando não responde, e se recupera sem reiniciar. A versão tem uma só fonte, `app/__init__.py`, e começa com o nome da pasta do marco. Os marcos seguintes ampliam este contrato.

## Learning Hub

O consumidor, o lock e os casos negativos chegam no Sprint 7.
