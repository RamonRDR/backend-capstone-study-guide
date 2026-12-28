# Changelog

[English](../../CHANGELOG.md) · [Português](CHANGELOG.pt-BR.md) · [Español](CHANGELOG.es.md)

## 1.0.0

[Notas da versão](../releases/v1.0.0.pt-BR.md)

A primeira versão tem o currículo completo em três idiomas, os sete marcos do Stockhouse, as pastas de prática, os projetos, a referência, as avaliações, o contrato de integração e a identidade visual V1.

### Histórico do desenvolvimento

- Documentos básicos, um pequeno projeto de exemplo e CI no Ubuntu e no Windows.
- Sprint 1: documentos de fundação, dez ADRs, o currículo planejado (12 módulos, 96 entradas) com o schema e o validador, o mapa de sobreposição e o Stockhouse 0.1 com PostgreSQL, que substitui o projeto de exemplo.
- Sprint 2: M00 com sete aulas e respostas, e o verificador que o aluno usa em cada marco, provado no CI com oito defeitos plantados.
- Sprint 3: M01, M02 e M03 com 24 aulas e respostas, e o Stockhouse 0.2 com migrações, dados de exemplo, consultas e os documentos do projeto, provado no CI com mais seis defeitos plantados.
- Sprint 4: M04, M05 e M06 com 22 aulas e respostas, e o Stockhouse 0.3 a 0.5 com movimentos, transferências, reservas, login, papéis, autoria e uma suíte que julga a si mesma, provado no CI com mais 27 defeitos plantados.
- Sprint 5: M07 e M08 com 15 aulas e respostas, a referência do M10 com 100 registros, e o Stockhouse 0.6 e 1.0 com uma imagem, um ensaio da loja, workflows, uma linha de log por requisição e as páginas que encerram o projeto, provado no CI a partir de uma cópia limpa e com mais oito defeitos plantados.
- Sprint 6: oito projetos (M09) com soluções comentadas, e 36 quizzes, 12 desafios, 24 perguntas técnicas e três entrevistas simuladas (M11), todos com respostas. O `practice/exercise.py` inicia e confere os projetos e os desafios. O CI prova que cada resposta passa, que cada início não passa, e que 102 defeitos plantados são recusados.
- Sprint 7: uma revisão final do guia inteiro, o contrato de integração, a página de handoff e um consumidor de referência que recusa conteúdo alterado ou inseguro. O workflow de release do Stockhouse 0.6 e 1.0 agora inicia a imagem exata antes de publicá-la.
- Sprint 8: a identidade visual, com um arco de pedras em verde-oliva, o README final nos três idiomas, a página do currículo completo e verificações que os comparam com os dados.
- Sprint 9: notas da versão nos três idiomas, com os números comparados com o currículo, e a versão no README. O conteúdo não mudou.
