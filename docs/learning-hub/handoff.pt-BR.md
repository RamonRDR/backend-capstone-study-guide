# Entrega para o Learning Hub

[English](handoff.md) · [Português](handoff.pt-BR.md) · [Español](handoff.es.md)

Esta página explica como um site pode usar o conteúdo deste guia com segurança. **Estado: nenhuma integração está ativa.** Nenhum site usa este conteúdo ainda.

## O que o site recebe

- O [contrato](../../integration/contract.json) informa o guia, os idiomas, os arquivos de dados e os caminhos congelados.
- O [manifesto](../../curriculum/manifest.json) lista os 12 módulos e as 96 entradas em ordem, com IDs que nunca mudam. O [schema](../../schemas/curriculum-manifest.schema.json) diz quais campos existem.
- Os arquivos JSON em [assessments](../../assessments/quizzes.json) guardam os quizzes, desafios, perguntas e entrevistas simuladas. As respostas vêm nos mesmos arquivos, então o site precisa escondê-las até a pessoa pedir.
- As aulas, os projetos e a referência são páginas Markdown em três idiomas.

Os arquivos fora dos caminhos congelados, como esta página e o README principal, não fazem parte do snapshot. Um link para um deles deve abrir no GitHub.

## Regras para o consumidor

1. Use um SHA de commit completo. Branch, tag ou SHA curto são recusados.
2. Guarde o lock no consumidor, fora deste repositório. Ele registra o commit, a árvore e o ID do Git, o SHA-256 e o tamanho de cada arquivo.
3. Leia os arquivos pelo Git e recuse links simbólicos, submódulos, caminhos inseguros e arquivos faltando, sobrando ou alterados.
4. Valide os dados com as suas próprias cópias do contrato, do schema e dos validadores, nunca com as do snapshot.
5. Nunca execute código do snapshot. `local_only` significa que a pessoa executa o código no próprio computador. O site só o mostra.
6. Trate o Markdown como texto não confiável: não aceite HTML nem scripts vindos dele.
7. Ative um snapshot só depois que todas as verificações passarem, e guarde o anterior.

O lock prova que o conteúdo é o que foi aprovado. Ele não prova que o conteúdo é bom, então uma pessoa o revisa antes de aprovar o lock.

## O consumidor de referência

O [script](../../scripts/consumer.py) segue estas regras só com Python 3.12 e Git. Execute-o a partir de uma cópia confiável deste repositório. `GUIDE` é um clone que tem o commit, e `STORE` é uma pasta do consumidor:

```text
python -m scripts.consumer lock GUIDE COMMIT > lock.json
python -m scripts.consumer check GUIDE lock.json
python -m scripts.consumer activate GUIDE lock.json STORE
python -m scripts.consumer rollback STORE
```

- `lock` descreve um commit. Ele não o aprova.
- `check` compara o commit com o lock e valida o conteúdo.
- `activate` verifica, guarda o snapshot e só então o torna ativo. Se uma verificação falhar, o snapshot ativo continua o mesmo.
- `rollback` verifica de novo o snapshot anterior e o torna ativo.

Os [testes](../../tests/test_consumer.py) mostram o que é recusado. Um site pode usar outra linguagem, desde que recuse os mesmos casos.

## Antes de uma integração

- [ ] A versão 1.0.0 está publicada, e o commit dela é o do lock
- [ ] Uma pessoa revisou o conteúdo e aprovou o lock
- [ ] O site recusa os casos dos testes
- [ ] Os três idiomas, a ordem, os links e as respostas escondidas foram conferidos no site
- [ ] A volta para o snapshot anterior foi testada no site

Cada atualização do conteúdo repete esta lista com um novo commit e um novo lock. Uma mudança na estrutura dos dados precisa de um novo `schemaVersion` e de um [ADR](../adr/0007-integration-contract.pt-BR.md) revisado.
