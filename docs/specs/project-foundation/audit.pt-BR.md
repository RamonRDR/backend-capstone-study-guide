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
