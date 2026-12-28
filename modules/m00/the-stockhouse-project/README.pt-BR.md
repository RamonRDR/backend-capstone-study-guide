# O projeto Stockhouse

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar-se nos marcos do Stockhouse e comparar um com o seguinte

## Pré-requisitos

[O cliente e o pedido](../the-client-and-the-request/README.pt-BR.md) e [Git](https://git-scm.com/downloads).

## Conceitos

O Stockhouse é o serviço que atende ao pedido de Marina: uma API que sabe o que existe em cada depósito. Neste guia ele cresce em sete marcos. Um marco é uma versão que funciona do começo ao fim, mesmo quando faz pouco.

| Marco | Pronto depois do | O que ele faz |
|---|---|---|
| 0.1 | M02 | Dizer se está no ar e pronto para trabalhar |
| 0.2 | M03 | Criar as tabelas com uma migração e carregar dados de exemplo |
| 0.3 | M04 | Registrar entradas, saídas, transferências e reservas |
| 0.4 | M05 | Pedir login e registrar quem fez o quê |
| 0.5 | M06 | Provar as regras com uma suíte de testes completa |
| 0.6 | M07 | Iniciar com um comando e passar por um pipeline |
| 1.0 | M08 | Estar documentado, demonstrado e entregue |

Cada marco é uma pasta completa, não uma lista de mudanças. Se você travar, pode comparar a sua versão com a pronta, ou copiar a pronta e continuar dali. A pasta mostra uma boa solução, não a única.

## Exemplos

Baixe o guia e copie o primeiro marco para uma pasta sua, ao lado dele:

```bash
git clone https://github.com/RamonRDR/backend-capstone-study-guide.git
cp -r backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

No PowerShell, a cópia é:

```powershell
Copy-Item -Recurse backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

Abra `my-stockhouse/app/__init__.py`, mude a versão para `0.1.1` e salve. Depois peça ao Git a diferença entre as duas pastas. Elas não precisam ser um repositório:

```bash
git diff --no-index backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

## Resultados esperados

As linhas que começam com o sinal de menos estão no marco, e as que têm o sinal de mais estão na sua cópia:

```diff
 """Stockhouse: stock of a fictional company with more than one warehouse."""
-__version__ = "0.1.0"
+__version__ = "0.1.1"
```

O mesmo comando compara dois marcos, por exemplo o 0.1 com o 0.2, quando você chegar ao M03. Acrescente `--stat` para ver só os nomes dos arquivos que mudaram. Comece por aí: a lista de arquivos diz onde olhar.

## Erros comuns

Editar os arquivos dentro de `stockhouse/0.1`: você perde a versão de comparação. Trabalhe só em `my-stockhouse`. Copiar o próximo marco antes de tentar: você terá o código, mas não a decisão. Comparar depois de executar o serviço: o Python cria pastas `__pycache__`, que também aparecem na diferença e podem ser ignoradas.

## Segurança

O guia também tem pastas com defeitos plantados, como `practice/defects`. Eles estão errados de propósito, e cada um avisa isso. Não copie código dali.

## Atividade guiada

Volte a versão para `0.1.0`. Depois leia os quatro arquivos de `my-stockhouse/app`, que juntos têm menos de 90 linhas, e responda:

1. Que arquivo é o único que sabe como chegar ao PostgreSQL?
2. De onde vem o endereço do banco, e o que acontece quando ele falta?
3. Que frases da mensagem de Marina o marco 0.1 já resolve?

Compare com a [resposta](../answers/README.pt-BR.md#o-projeto-stockhouse).

## Resumo

O Stockhouse cresce em sete versões completas. Trabalhe na sua cópia, deixe os marcos intactos e use `git diff --no-index` para ver o que separa um do outro.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O cliente e o pedido](../the-client-and-the-request/README.pt-BR.md) · [Próxima: Preparar o ambiente](../preparing-the-environment/README.pt-BR.md)
