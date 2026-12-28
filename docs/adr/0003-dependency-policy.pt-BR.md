# Pacotes, imagens e versões fixadas

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

O Stockhouse usa só ferramentas que as etapas anteriores da trilha já ensinam: FastAPI, SQLAlchemy, Psycopg, Alembic, pytest, PostgreSQL, Docker Compose e GitHub Actions. Todos os marcos compartilham um só conjunto de pacotes travados em `stockhouse/requirements`, com versões exatas e hashes para Linux e Windows. Um marco que constrói uma imagem traz uma cópia dessa pasta, porque uma imagem é construída a partir de uma só pasta, e um teste mantém as cópias iguais. Um pacote entra na trava só no sprint que o usa. As imagens são fixadas por tag e digest SHA-256, e as actions, pelo SHA completo do commit. Os validadores e os testes deles usam só a biblioteca padrão do Python. As versões são revisadas antes de cada release, e uma atualização é um PR focado.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
