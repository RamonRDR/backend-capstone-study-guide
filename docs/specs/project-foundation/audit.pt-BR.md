# Auditoria

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Conferido localmente em 28/12/2026 no Linux:

- O validador da fundação, o validador do currículo e os testes unitários passam, só com a biblioteca padrão.
- O Stockhouse 0.1 passa nos testes com o PostgreSQL 17 no Docker e com o PostgreSQL 16 instalado diretamente. Nos dois, ele inicia, informa a versão, continua no ar quando o banco para e volta a ficar pronto quando o banco retorna.
- Todo link do mapa de sobreposição leva a um arquivo que existe na release publicada, nos três idiomas.

Repositório conferido por leitura em 28/12/2026: público, MIT, `main` em `2c64c2e`. O ruleset `main protection` (30489965) está ativo e exige os quatro checks em modo estrito.

Este registro não verifica: os runners do GitHub e o Codex Review. A evidência deles fica no PR.

## Sprint 2

O Sprint 1 foi encerrado em 28/12/2026: o PR 2 entrou por squash como `9b39642`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux, com Python 3.13 e PostgreSQL 17 no Docker:

- Os comandos do M00 foram executados em uma pasta separada, como um aluno faz, e as saídas mostradas vêm deles.
- O verificador aceita o Stockhouse 0.1 com o banco rodando e parado, e recusa os oito defeitos plantados, cada um com os problemas exatos esperados. Quatro deles passam enquanto o banco está rodando, e a aula sobre o `/ready` mostra por que os dois estados importam.
- Os links para outros guias levam a releases publicadas, nos três idiomas.

Não verificado: a instalação do Python, do Docker e do PostgreSQL, que foi lida na documentação oficial. Os comandos PowerShell que copiam arquivos e tratam a variável foram executados com o PowerShell 7 no Linux, não no Windows; o script de ativação e o `curl.exe` não foram executados.

## Sprint 3

O Sprint 2 foi encerrado em 28/12/2026: o PR 3 entrou por squash como `85e3943`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux, com Python 3.13 e PostgreSQL 17 no Docker:

- Os comandos do M02 e do M03 que mexem no serviço foram executados em pastas separadas, como um aluno faz, e as saídas mostradas vêm deles. O caminho do M03 termina no Stockhouse 0.2, com 32 testes e nenhum problema no verificador.
- O Stockhouse 0.2 migra um banco vazio, carrega os dados de exemplo duas vezes e passa nos próprios testes. O verificador recusa os seis defeitos plantados dele com o banco rodando, vazio e parado.
- O experimento do M01 vende 20 unidades quando existem 5. O CI repete o experimento e confere que a tabela dele sumiu.
- Com esta configuração, o `alembic check` não enxerga a falta de uma restrição `CHECK`. A aula diz isso, e um teste tenta quebrar cada regra.

Não verificado: as aulas no Windows, os caminhos do M01 ao M03 sem Docker e as telas do GitHub. Os comandos PowerShell destes módulos foram lidos ou analisados, e só alguns foram executados, com o PowerShell 7 no Linux. As medidas da aula de índices são de uma só máquina. As definições dos códigos de status HTTP não foram comparadas com a RFC 9110.

## Sprint 4

O Sprint 3 foi encerrado em 28/12/2026: o PR 4 entrou por squash como `cd07dcd`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux, com Python 3.13 e PostgreSQL 17 no Docker:

- Os comandos do M04, M05 e M06 foram executados em pastas separadas, como um aluno faz, cada caminho partindo do marco anterior, e as saídas mostradas vêm deles. Os caminhos terminam no Stockhouse 0.3, 0.4 e 0.5, sem nenhum problema no verificador.
- As suítes dos marcos passam com 108, 150 e 175 testes. O verificador recusa 12, 12 e 3 defeitos plantados.
- A suíte do 0.5 percebe os 12 defeitos plantados dela. A suíte do 0.4 não vê quatro deles, e mais um faz com que ela rode sem fim. O M06 ensina com esses buracos, por isso o 0.3 e o 0.4 continuam com eles.
- O experimento do M01 vende unidades que não existem, e o corrigido do M04 não vende. O CI repete os dois.
- A escrita das aulas achou defeitos no nosso próprio serviço. Agora o erro do banco esconde os valores do comando, que incluíam o hash de uma senha, e uma migração que falha fecha a conexão a partir do 0.5. O nome com letra maiúscula, que pode ser cadastrado e nunca consegue entrar, está escrito como item aberto.

Não verificado: as aulas no Windows e sem Docker, e os comandos delas no Windows PowerShell 5.1. O CI roda os marcos e o verificador no Windows, mas não os passos das aulas. Os tempos e a memória medidos são de uma só máquina. A perda de uma chave salva em transação própria foi deduzida, não executada. As definições dos códigos de status HTTP não foram comparadas com a RFC 9110. Os defeitos plantados provam só que esses defeitos são percebidos.

## Sprint 5

O Sprint 4 foi encerrado em 28/12/2026: o PR 5 entrou por squash como `6b545e1`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux, com Python 3.13, Docker com Compose e PostgreSQL 17:

- Os comandos do M07 e do M08 foram executados em pastas separadas, como um aluno faz, do 0.5 ao 0.6 e do 0.6 ao 1.0. Os caminhos terminam com 189 e 204 testes, nenhum problema no verificador, e 14 e 16 defeitos plantados percebidos.
- Uma cópia limpa do 0.6 e do 1.0 constrói a imagem e sobe com um comando. O processo não é root, e a imagem tem só quatro nomes. Com as configurações da loja, a mesma imagem recusa a senha pública e as pessoas de exemplo. O CI repete isso no Ubuntu.
- Uma cópia dos dados foi restaurada em outro banco, o banco foi parado e religado com o serviço no ar, e a versão 0.6.0 rodou com os dados da 1.0.0.
- A escrita das aulas achou lacunas nas nossas próprias páginas. O `delivery.md` agora diz que uma imagem antiga precisa de `--no-deps` depois de uma migração nova, que o `/ready` não lê as linhas, e como migrar sem parar as vendas. O `closing.md` admite que não há comando para uma senha esquecida, e que um 503 pode estar errado quando a conexão cai na hora do commit.
- O CI achou um teste que dependia da sorte. No 0.5, no 0.6 e no 1.0, o teste da entrega repetida deixou escapar o defeito plantado 4 vezes em 20 execuções aqui. Agora ele decide a ordem e percebeu o defeito 20 vezes em 20, assim como o das transferências opostas. A resposta do M06 conta essa história.
- As 76 páginas oficiais da referência foram abertas.

Não verificado: os workflows do aluno no GitHub, que foram conferidos com o actionlint e com a execução dos passos aqui; a publicação de uma imagem ou de uma release; as aulas no Windows e com um PostgreSQL instalado. O CI no Windows roda os marcos e o verificador com um PostgreSQL nativo, mas nenhum container. As páginas para a próxima pessoa não foram testadas por alguém que nunca viu o projeto. O caso do 503 na hora do commit foi achado pela leitura, não reproduzido. Na referência, duas âncoras de páginas oficiais e o texto dos códigos de status na RFC 9110 não foram confirmados. Os tempos e os tamanhos são de uma só máquina.
