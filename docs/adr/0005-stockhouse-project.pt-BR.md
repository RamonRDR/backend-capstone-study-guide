# O Stockhouse e os marcos dele

[English](0005-stockhouse-project.md) · [Português](0005-stockhouse-project.pt-BR.md) · [Español](0005-stockhouse-project.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Um só projeto atravessa o guia inteiro: o Stockhouse, a API de estoque de uma empresa fictícia com mais de um depósito. Ele tem sete marcos, de 0.1 a 0.6 e o 1.0. Cada um é uma cópia completa na própria pasta, `stockhouse/<marco>`, que inicia, chega ao PostgreSQL e passa nos próprios testes. O marco pronto é a solução dos módulos dele e o ponto de partida dos seguintes, então o aluno pode comparar ou retomar a qualquer momento.

As cópias repetem código de propósito. O aluno lê uma pasta, não um histórico de remendos, e o CI executa todos os marcos em cada PR, então um marco antigo não estraga em silêncio. A alternativa, uma só aplicação com tags ou remendos, ocuparia menos espaço, mas esconderia o estado que a aula descreve. Uma correção que vale para vários marcos é feita em todos no mesmo PR.

O Stockhouse usa PostgreSQL desde o primeiro marco, porque pedidos simultâneos e migrações se comportam de outro modo no SQLite. Ele não copia os projetos de estoque dos outros guias.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
