# Simulado de entrevista Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** fundamental · 30 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

Você se candidata a uma primeira vaga de desenvolvimento backend, em uma equipe pequena que mantém os sistemas internos de lojas. A pessoa que entrevista leu seu currículo, viu o Stockhouse nele e não abriu o código. Ela quer ouvir como você pensa, então diga em voz alta o que está olhando e o que não sabe.

## Etapa 1: Apresente um serviço que você construiu

**6 minutos**

"Me fale desse Stockhouse, em uns três minutos. Depois vou fazer duas perguntas: qual parte foi a mais difícil, e o que o projeto não prova?"

## Etapa 2: Leia uma função

**8 minutos**

"Esta função deveria dizer quantas unidades, de todos os produtos, há em um depósito. O Norte tem 25 lâmpadas e 65 cabos. O Leste foi cadastrado ontem e nunca recebeu nada. Não existe depósito com o código WEST. O que a função responde para `NORTH`, para `EAST` e para `WEST`? O que você mudaria, e quais testes escreveria?"

```python
def warehouse_total(engine: Engine, code: str) -> dict:
    with transaction(engine) as session:
        units = session.scalar(
            select(func.sum(Balance.quantity))
            .join(Warehouse, Warehouse.id == Balance.warehouse_id)
            .where(Warehouse.code == code))
    return {"warehouse": code, "units": units}
```

## Etapa 3: Duas pessoas venderam a última unidade

**7 minutos**

"Resta uma lâmpada. Duas pessoas apertam o botão no mesmo segundo, e as duas leem 'vendido'. O código lê o saldo, confere se é pelo menos 1 e escreve o novo número, tudo em uma transação. Como isso aconteceu? Como você evitaria, e o que a segunda pessoa vê então?"

## Etapa 4: Uma frase que não está clara

**5 minutos**

"Um cliente escreve: 'Quero que o sistema avise sobre produtos velhos.' Você tem cinco minutos com ele. O que você pergunta, e o que faz depois da conversa?"

## Etapa 5: Sexta-feira, cinco da tarde

**4 minutos**

"Você tem uma pequena mudança pronta para entregar. Um teste falha, e parece não ter nada a ver com a sua mudança. Você roda de novo, e ele passa. Um colega diz 'manda'. O que você faz?"

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/junior/answers/README.pt-BR.md)
