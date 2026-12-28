# Your Own Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Levar um serviço da sua escolha do pedido a uma demonstração revisada com rubrica.

**Nível:** Senior · **Tempo:** 20-40 horas · **Antes:** [Fechar a versão 1.0.0](../../modules/m08/closing-version-one/README.pt-BR.md)

## Contexto

O Stockhouse tinha uma cliente, um plano e um guia ao seu lado. Desta vez ninguém diz o que construir. Você escolhe um serviço pequeno, para uma pessoa que existe ou poderia existir, e o leva do primeiro pedido até uma demonstração que outra pessoa revisa.

Este é o projeto para mostrar em uma entrevista. O que o torna bom não é o tamanho. É que cada parte pode ser explicada: por que existe, como você sabe que funciona e o que você deixou de fora.

## Requisitos

Escolha o assunto primeiro. Um bom assunto passa por estas quatro perguntas:

- **Existe uma regra que duas pessoas ao mesmo tempo podem quebrar?** Sem isso, o serviço é só um formulário sobre uma tabela.
- **Você consegue dizê-lo em uma frase para quem não programa?** Se precisar de três, é grande demais.
- **Cabe em três ou quatro tabelas?** Deixe o resto para uma segunda versão.
- **Pode viver só com dados inventados?** Evite saúde, dinheiro de pessoas reais e crianças.

Não pode ser um estoque nem o serviço da solução. Algumas ideias: a fila de uma oficina de consertos, as ferramentas que vizinhos emprestam uns aos outros, os lugares de um teatro pequeno, os turnos de um grupo de voluntários. Depois entregue:

1. Os oito documentos da pasta, no idioma que você preferir. Cada `TODO` diz o que vai no lugar dele.
2. O serviço, em um repositório próprio, com as tabelas criadas por migrações e a regra principal protegida pelo banco.
3. Testes com um banco de verdade, um deles com duas requisições ao mesmo tempo em uma ordem que o teste decide.
4. Login e pelo menos uma operação que nem todos podem usar.
5. Um `README.md` com o qual outra pessoa o inicia sem perguntar nada a você.
6. Uma cópia dos dados que foi restaurada, e não só feita.
7. Uma demonstração de dez minutos para uma pessoa e uma revisão com a rubrica abaixo.

## Início

Em um terminal com o ambiente do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/your-own-service ../your-own-service
cd ../your-own-service
git init
git add -A
git commit -m "docs: start the project"
```

A pasta só tem documentos, numerados na ordem do trabalho. Comece pelo [pedido](../../practice/m09/your-own-service/start/1-request.md) e pare ali até ter respostas de uma pessoa. Se você inventar o cliente, peça a alguém que faça esse papel e mude de ideia uma vez.

Coloque o código na mesma pasta e faça um commit de cada fatia quando ela funcionar. Escreva cada documento no momento dele: um projeto técnico escrito depois do código só descreve o código. Quando quiser ver o que falta, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/your-own-service ../your-own-service
```

## O que o verificador vê

Muito pouco: que os oito documentos existem e que não sobrou nenhum `TODO` neles. Ele não abre o seu código, não executa os seus testes e não distingue uma decisão boa de uma ruim. Zero problemas quer dizer que os documentos estão completos, e nada mais.

O resto cabe às pessoas. Entregue a rubrica a alguém que não viu você trabalhar, deixe essa pessoa iniciar o serviço sozinha e fique em silêncio nos primeiros dez minutos. Leia a [solução](solution/README.pt-BR.md) depois de escrever os seus requisitos, para que ela não escolha por você.

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Pedido | Começa pela tecnologia | Os desejos foram copiados como requisitos | O problema está claro, e alguns desejos ficaram de fora com um motivo |
| A regra | Só em uma frase | No código, e duas pessoas ao mesmo tempo a quebram | No banco, com um teste de duas ao mesmo tempo |
| Prova | "Na minha máquina funciona" | Testes que ninguém viu falhar | Cada teste importante foi visto falhando, e a saída real está no documento |
| Entrega | Só funciona onde foi escrito | Inicia em outro lugar, e ninguém restaurou uma cópia | Outra pessoa o iniciou sozinha, e uma cópia foi restaurada |
| Honestidade | Nenhum limite está escrito | Uma lista de limites, sem motivos | O que falta, por quê, e o que mudaria as suas decisões |

## Extensões

1. A pessoa que pediu o serviço agora quer algo que quebra uma das suas decisões. Que documento muda primeiro?
2. Apresente o serviço em dois minutos, sem tela, a alguém que programa. O que você diz, e o que espera que perguntem?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Inherited Service Rescue](../inherited-service-rescue/README.pt-BR.md)
