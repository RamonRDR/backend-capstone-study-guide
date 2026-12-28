# Critérios de aceite

[English](acceptance-criteria.md) · [Português](acceptance-criteria.pt-BR.md) · [Español](acceptance-criteria.es.md)

Um item marcado tem evidência no repositório; os outros dependem do GitHub.

## Sprint 1

- [x] AC-01.01 · Documentos de fundação e dez ADRs em três idiomas
- [x] AC-01.02 · Manifesto com 12 módulos e 96 entradas planejadas, IDs estáveis, objetivos e pré-requisitos
- [x] AC-01.03 · Schema e validador recusam todos os casos negativos
- [x] AC-01.04 · Mapa de sobreposição conferido com os guias publicados
- [x] AC-01.05 · O Stockhouse 0.1 passa nos testes, inicia, perde o banco e se recupera, com o PostgreSQL no Docker e sem o Docker
- [x] AC-01.06 · Toda action é fixada pelo SHA completo do commit
- [x] AC-01.07 · Repositório público, licença MIT e configurações aprovadas, conferidos por leitura
- [x] AC-01.08 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-01.09 · Quatro checks obrigatórios em modo estrito, conferidos por leitura
- [x] AC-01.10 · Codex Review e auditoria separada no HEAD exato
- [x] AC-01.11 · Squash autorizado e conferência da main depois do merge

## Sprint 2

- [x] AC-02.01 · Sete aulas do M00 em três idiomas, com o mesmo código, respostas e navegação
- [x] AC-02.02 · Toda saída mostrada foi observada no Linux, e cada limite da conferência está escrito na aula ou na auditoria
- [x] AC-02.03 · O verificador aceita o Stockhouse 0.1 e recusa os oito defeitos plantados, cada um pelo motivo esperado, com o banco rodando e parado
- [x] AC-02.04 · A mesma prova passa no Ubuntu e no Windows
- [x] AC-02.05 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-02.06 · Codex Review e auditoria separada no HEAD exato
- [x] AC-02.07 · Squash autorizado e conferência da main depois do merge

## Sprint 3

- [x] AC-03.01 · Vinte e quatro aulas do M01, M02 e M03 em três idiomas, com o mesmo código, respostas e navegação
- [x] AC-03.02 · Toda saída mostrada foi observada no Linux, e cada limite da conferência está escrito na aula ou na auditoria
- [x] AC-03.03 · O Stockhouse 0.2 migra um banco vazio, carrega os dados de exemplo duas vezes sem duplicar e passa nos próprios testes
- [x] AC-03.04 · O verificador recusa os defeitos plantados do 0.1 e do 0.2, cada um pelo motivo esperado, em cada estado do banco
- [x] AC-03.05 · O experimento do M01 mostra a venda sem estoque no CI e não deixa tabela para trás
- [x] AC-03.06 · A mesma prova passa no Ubuntu e no Windows
- [x] AC-03.07 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-03.08 · Codex Review e auditoria separada no HEAD exato
- [x] AC-03.09 · Squash autorizado e conferência da main depois do merge

## Sprint 4

- [x] AC-04.01 · Vinte e duas aulas do M04, M05 e M06 em três idiomas, com o mesmo código, respostas e navegação
- [x] AC-04.02 · Toda saída mostrada foi observada no Linux, e cada limite da conferência está escrito na aula ou na auditoria
- [x] AC-04.03 · Requisições simultâneas nunca vendem unidades que não existem, e uma requisição repetida com a mesma chave muda o estoque uma vez
- [x] AC-04.04 · Toda operação fora da lista pública recusa uma requisição sem token, e só gerentes corrigem o estoque
- [x] AC-04.05 · O verificador recusa os defeitos plantados do 0.3, do 0.4 e do 0.5, cada um pelo motivo esperado
- [x] AC-04.06 · A suíte do Stockhouse 0.5 percebe os doze defeitos plantados dela
- [x] AC-04.07 · A mesma prova passa no Ubuntu e no Windows
- [x] AC-04.08 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-04.09 · Codex Review e auditoria separada no HEAD exato
- [x] AC-04.10 · Squash autorizado e conferência da main depois do merge

## Sprint 5

- [x] AC-05.01 · Quinze aulas do M07 e do M08 em três idiomas, com o mesmo código, respostas e navegação
- [x] AC-05.02 · Doze categorias de referência com 100 registros, cada um com sintaxe, exemplo, cuidado, aula e página oficial, conferidos por um teste
- [x] AC-05.03 · Toda saída mostrada foi observada no Linux, e cada limite da conferência está escrito na aula ou na auditoria
- [x] AC-05.04 · Uma cópia limpa do 0.6 e do 1.0 sobe com um comando, sem root e só com o que o serviço precisa na imagem
- [x] AC-05.05 · A mesma imagem recusa a senha pública e as pessoas de exemplo com as configurações da loja
- [x] AC-05.06 · Toda resposta do 1.0 tem um número escolhido pelo serviço, e o log não tem senha, token nem nome
- [x] AC-05.07 · As suítes percebem os 14 e os 16 defeitos plantados delas, e o verificador recusa os 8 do 0.6 e do 1.0
- [x] AC-05.08 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-05.09 · Codex Review e auditoria separada no HEAD exato
- [x] AC-05.10 · Squash autorizado e conferência da main depois do merge

## Sprint 6

- [x] AC-06.01 · Oito projetos com soluções nos três idiomas: três Junior, três Mid-level e dois Senior
- [x] AC-06.02 · 36 quizzes, 12 desafios, 24 perguntas e três entrevistas simuladas de 30, 45 e 60 minutos, cada um com a sua resposta
- [x] AC-06.03 · Os testes fixos aceitam a resposta de cada projeto e desafio, e recusam o início e todo defeito plantado
- [x] AC-06.04 · No projeto só com documentos, o verificador procura partes em aberto, e a página diz que o resto precisa de uma pessoa e da rubrica
- [x] AC-06.05 · As páginas das avaliações são iguais aos dados, e 15 quizzes são provados pela execução
- [x] AC-06.06 · Os testes falham quando falta uma contagem, um idioma, uma resposta ou um link para uma aula
- [x] AC-06.07 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-06.08 · Codex Review e auditoria separada no HEAD exato
- [x] AC-06.09 · Squash autorizado e conferência da main depois do merge

## Sprint 7

- [x] AC-07.01 · As aulas, as respostas e a referência foram lidas por inteiro em português, os projetos e as avaliações foram lidos em inglês, e as outras páginas foram lidas por amostra
- [x] AC-07.02 · Os três idiomas têm o mesmo código, os mesmos títulos, listas e tabelas em todas as páginas publicadas, e cada diferença restante foi revisada
- [x] AC-07.03 · O contrato, o lock externo e os caminhos congelados estão definidos, e a página de handoff existe nos três idiomas
- [x] AC-07.04 · O consumidor de referência recusa versões flutuantes, links, submódulos, caminhos inseguros, arquivos alterados, ausentes ou a mais, e conteúdo inválido
- [x] AC-07.05 · O consumidor não executa nada do snapshot, e a volta ao snapshot anterior é testada
- [x] AC-07.06 · O workflow de release dos marcos 0.6 e 1.0 inicia e confere a imagem exata que publica
- [x] AC-07.07 · CI aprovado no Ubuntu e no Windows, com logs lidos
- [x] AC-07.08 · Codex Review e auditoria separada no HEAD exato
- [x] AC-07.09 · Squash autorizado e conferência da main depois do merge

## Sprint 8

- [x] AC-08.01 · Símbolo e cor escolhidos pelo mantenedor em uma prancha de opções, antes da arte final
- [x] AC-08.02 · Mesma geometria e layout dos outros guias, com 22 arquivos em SVG e PNG
- [x] AC-08.03 · Arquivos SVG sem scripts, endereços externos ou texto vivo, com a origem e o SHA-256 de cada arquivo registrados
- [x] AC-08.04 · Os números do card comparados com o currículo pelo CI
- [x] AC-08.05 · README nos três idiomas com banner, badges de idioma e dos guias, badges técnicos, pré-requisitos e a tabela dos módulos
- [x] AC-08.06 · A página do currículo completo lista cada entrada uma vez e em ordem, em três idiomas, e o CI a compara com o manifesto
- [x] AC-08.07 · Arte final e README aprovados pelo mantenedor
- [x] AC-08.08 · CI passa no Ubuntu e no Windows, com logs lidos
- [x] AC-08.09 · Codex Review e auditoria separada no HEAD exato
- [x] AC-08.10 · Squash autorizado e conferência da main depois do merge

## Sprint 9

- [x] AC-09.01 · Notas da versão em três idiomas, com os números comparados com o currículo pelo CI
- [x] AC-09.02 · Versão e link para as notas no README, e changelog fechado para a 1.0.0
- [x] AC-09.03 · Descrição, site, licença e tópicos do repositório revisados
- [x] AC-09.04 · Nenhuma mudança nas aulas, nos projetos, na referência e nas avaliações
- [ ] AC-09.05 · CI passa no Ubuntu e no Windows, com logs lidos
- [ ] AC-09.06 · Codex Review e auditoria separada no HEAD exato
- [ ] AC-09.07 · Squash autorizado e conferência da main depois do merge
- [ ] AC-09.08 · Imagem de prévia enviada nas configurações pelo mantenedor
- [ ] AC-09.09 · Tag e release autorizadas, e conferidas depois da publicação
