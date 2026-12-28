# Issues e marcos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever issues que podem ser iniciadas sem uma conversa e agrupá-las em marcos

## Pré-requisitos

[Fatias verticais](../vertical-slices/README.pt-BR.md). O GitHub é opcional aqui. Para conhecer as telas dele, veja [issues, labels, milestones e projects](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/github/03-issues-and-planning/README.pt-BR.md).

## Conceitos

Uma fatia ainda é grande demais para começar em uma terça à noite. Uma **issue** é um pedaço dela, escrito para que alguém consiga começar. O teste é simples: uma pessoa que não participou da conversa conseguiria começar hoje e saber quando parar? Essa pessoa pode ser você, daqui a três semanas.

Quatro partes bastam:

- **Título:** o resultado, não a atividade. "Recusar uma saída maior que o disponível", não "mexer nas saídas".
- **Por quê:** o requisito e uma frase de contexto.
- **Pronta quando:** algumas verificações de sim ou não, tiradas dos exemplos de aceite.
- **Fora daqui:** o que uma pessoa cuidadosa poderia acrescentar, e não deveria.

Não escreva o código na issue. Se você já sabe como fazer, uma dica basta. E escreva só as issues do próximo marco: as do 0.6 vão mudar antes de você chegar lá. Para elas, por enquanto, a fatia no plano basta.

Um **marco** agrupa as issues que formam uma versão. Ele termina quando a versão pode ser mostrada, não quando a maioria das issues está fechada: nove de dez fechadas ainda pode significar que nada funciona.

## Exemplos

Alguém escreveu esta issue com pressa:

```markdown
# Withdrawals

Do the withdrawals like Marina said. Take care with the stock problem!
```

O mesmo trabalho, para o marco 0.3, em uma versão que dá para começar:

```markdown
# Refuse a withdrawal beyond the available units

Milestone: 0.3. Requirement: R3.

## Why
Last month the shop sold 12 lamps that it did not have.

## Ready when
- [ ] With 25 lamps in North, a withdrawal of 25 is accepted and leaves 0.
- [ ] With 25 lamps in North, a withdrawal of 26 is refused.
- [ ] The refusal says how many units are available.
- [ ] After a refusal, the balance and the history are the same as before.

## Not here
Simultaneous withdrawals (Q1) have their own issue. 0.3 is not delivered without it.
```

## Resultados esperados

Leia as duas como uma pessoa nova na equipe. A primeira exige pelo menos três perguntas: o que Marina disse, que problema é esse e quando está pronta? A segunda responde. Ela também evita uma surpresa: diz que o Q1 falta, para onde ele foi e que o 0.3 não pode sair sem ele.

Escrever leva alguns minutos. Esse é o custo, e vale a pena quando o trabalho leva horas. Para um erro de digitação, o título basta.

## Erros comuns

"Melhorar", "mexer" e "tomar cuidado" em um título: ninguém sabe quando termina. Uma issue que leva mais de dois ou três dias: divida por resultado, não por arquivo. Copiar o requisito inteiro: escreva o ID, para existir um lugar só para mudar. Fechar uma issue porque o código foi escrito: feche quando cada verificação tiver sido vista.

## Segurança

Em um repositório público, qualquer pessoa lê as issues. Não cole um endereço com senha, um cliente real ou um log que você não leu. Se achar um problema de segurança em um projeto real, não abra uma issue pública. Procure antes a política de segurança dele.

## Atividade guiada

1. Liste o que você teria de perguntar antes de começar esta issue:

```markdown
# Improve the sample data

Add more products and make it work when we run it again.
```

2. Escreva três issues para o marco 0.2, que é a fatia 2 do plano: as tabelas, os dados de exemplo e as respostas às perguntas de Marina. Use as quatro partes. Salve em `docs/issues`, um arquivo Markdown para cada uma, ou abra no GitHub em um milestone chamado 0.2.
3. Leia cada uma como uma pessoa que nunca falou com Marina. Marque a primeira palavra sobre a qual você precisaria perguntar e corrija.

Compare com a [resposta](../answers/README.pt-BR.md#issues-e-marcos).

## Resumo

Uma issue está pronta para começar quando alguém de fora sabe por que ela existe, quando termina e o que não faz parte dela. Agrupe as issues por uma versão que dá para mostrar, e escreva só as próximas.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Fatias verticais](../vertical-slices/README.pt-BR.md) · [Próxima: Estimar e replanejar](../estimating-and-replanning/README.pt-BR.md)
