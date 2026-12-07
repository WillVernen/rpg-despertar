# O Despertar

**O Despertar** é um RPG de texto em desenvolvimento, criado em Python. Esta documentação apresenta os aspectos técnicos e os recursos do jogo sem revelar detalhes da aventura.

## Recursos disponíveis

- Menu principal para iniciar uma partida, carregar um jogo salvo ou sair.
- Combate por turnos com ataques, habilidades, magia, fuga quando permitida, uso de itens, consulta de status e análise de oponentes.
- Personagem com pontos de vida e mana, ataque, defesa, equipamento, inventário e moedas.
- Progressão por experiência: derrotar inimigos concede XP e pode aumentar o nível, os atributos, a mana máxima e os pontos de habilidade.
- Árvore de habilidades para aprender técnicas físicas, mágicas e de cura usando pontos de habilidade e mana.
- Itens de cura utilizáveis durante a exploração e os combates.
- Exploração com caminhos alternativos, eventos, masmorra, floresta, acampamento seguro que restaura vida e mana, e mercador.
- Encontros com furtividade, emboscadas, combate e chance de fuga.
- Sistema de loja para comprar itens e equipamentos e negociar itens do inventário.
- Salvamento e carregamento local do progresso, incluindo dados do personagem, progressão e posição atual.

## Como executar

Requisito: Python 3 instalado.

Na pasta do projeto, execute:

```bash
python main.py
```

No Windows, também é possível usar:

```bash
py main.py
```

O jogo é executado no terminal e apresenta as instruções de cada ação na tela. Os dados salvos são armazenados localmente em `savegame.json`, criado ao salvar a partida.

### Executável para Windows

Quem não tem Python pode baixar o `.zip` da página de [Releases](https://github.com/WillVernen/rpg-despertar/releases), extrair e abrir `ODespertar.exe`. Os saves e as opções ficam na mesma pasta do executável.

Para gerar o executável a partir do código (requer `pip install -r requirements-dev.txt`):

```bash
python tools/build_exe.py --versao 0.1.0
```

O resultado fica em `dist/`: `ODespertar.exe` e o pacote `ODespertar-<versão>-windows.zip`.

## Estrutura do projeto

```text
.
|-- main.py              # Inicialização e fluxo principal do jogo
|-- core/
|   |-- cenas/           # Exploração: cenas por área e registro de cenas
|   |   |-- __init__.py  # Registro de cenas, checkpoints e laço de exploração
|   |   |-- comum.py     # Utilitários compartilhados entre cenas
|   |   |-- masmorra.py  # Cenas da masmorra
|   |   `-- floresta.py  # Cenas da floresta
|   |-- dados/           # Catálogos com IDs estáveis
|   |   |-- itens.py     # Itens e equipamentos
|   |   |-- habilidades.py # Habilidades
|   |   |-- inimigos.py  # Inimigos
|   |   `-- moedas.py    # Moedas e formatação de valores
|   |-- combate.py       # Combate por turnos
|   |-- entidades.py     # Personagens, atributos, inventário e dinheiro
|   |-- habilidades.py   # Menu da árvore de habilidades
|   |-- historia.py      # Introdução narrativa
|   |-- loja.py          # Compras e negociações
|   |-- menu.py          # Menu principal
|   |-- save.py          # Salvamento, carregamento e migração de saves
|   |-- ui.py            # Entrada e saída do terminal
|   `-- utils.py         # Exibição gradual de texto
|-- tests/               # Testes automatizados (pytest)
|-- docs/                # Documentos de design e planejamento
|-- .gitignore           # Arquivos locais e temporários ignorados pelo Git
|-- LICENSE              # Licença MIT
`-- README.md            # Documentação do projeto
```

## Próximas melhorias

Possíveis evoluções para versões futuras:

- Expandir os sistemas de combate, equipamentos e progressão de personagem.
- Adicionar mais opções e consequências às escolhas de exploração.
- Ampliar os recursos de inventário, lojas e gerenciamento de itens.
- Ampliar a cobertura de testes automatizados.
- Adicionar recursos de áudio e elementos visuais.
- Adaptar a interface para disponibilizar o jogo em outras plataformas.

## Autor

Will Vernen

## Licença

Este projeto é distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE) para os termos completos.
