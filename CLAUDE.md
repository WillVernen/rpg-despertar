# O Despertar — contexto para o Claude

RPG de texto em Python 3 (terminal), sem dependências externas. Rodar: `python main.py`. Testes: `pytest`.

## Regras de sessão (economia de tokens)
- Trabalhe **apenas** na tarefa indicada de `docs/ROADMAP.md`; leia só os arquivos listados nela.
- **Não** leia `docs/RELATORIO_ANALISE.md`, a menos que eu peça.
- Ao concluir: rode `pytest`, marque a tarefa `[x]` no roadmap, atualize a linha "Estado atual" e proponha o commit `fase-X: resumo`.
- Respostas curtas; sem resumir o código de volta para mim.

## Narrativa
- Verdade da história: `docs/BIBLIA.md` (curta). Roteiro: `docs/ROTEIRO.md`: leia **só a seção (§) da tarefa**.
- Não leia `docs/IDEIAS_SEQUENCIA.md` (fora do escopo).

## Arquitetura atual (atualizar após a Fase 3)
- `main.py` — menu, novo jogo (intro + combate tutorial) e carregar.
- `core/entidades.py` — `Personagem`, `Jogador` (inventário, dinheiro em 4 moedas, XP, save dict), `Inimigo`.
- `core/combate.py` — `iniciar_combate(heroi, inimigo, batalha_tutorial, emboscada)` → `"vitoria" | "derrota" | "fuga"`.
- `core/exploracao.py` — cenas `cena_<id>(heroi) -> proximo_id`; despachante em `iniciar_exploracao`.
- `core/habilidades.py` — `CATALOGO_HABILIDADES` (chave = nome) + menu.
- `core/ui.py` — toda entrada/saída: `narrar`, `mostrar`, `ler`, `escolher(titulo, opcoes) -> chave`, `pausar`, `limpar`, `cabecalho`, `g`. Testes injetam I/O com `ui.configurar_io(entrada, saida)`. `combate.py` e `menu.py` já usam; os demais módulos ainda usam `print`/`input`/`limpar_tela`.
- `core/loja.py`, `core/save.py` (`savegame.json`), `core/historia.py`, `core/menu.py`, `core/utils.py` (`escrever_texto`).
- Progresso da história: flags em `heroi.progresso` (dict salvo no save).

## Convenções
- Código, nomes e textos em **português do Brasil**.
- O jogador escolhe o gênero do protagonista: texto que se refere a ele(a) nunca tem gênero fixo. Use `ui.g(heroi, "o Arquiteto", "a Arquiteta")` dentro de f-strings (passe a expressão inteira, com artigo). Lê `heroi.genero` (`"masculino"`/`"feminino"`; sem o atributo, vale masculino).
- Todo dano passa por `receber_dano` (nunca altere `vida` diretamente).
- Saves antigos devem continuar carregando (use `.get()` com valor padrão / migração).
- Não adicione dependências sem perguntar.
- Sem comentários do tipo `# NOVO` / `# ATUALIZADO`: o histórico fica no git.
