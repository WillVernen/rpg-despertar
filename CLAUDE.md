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

## Arquitetura atual
- `main.py` — menu, novo jogo (intro + combate tutorial) e carregar.
- `core/dados/` — catálogos com **IDs estáveis** (snake_case): `itens.ITENS` (+ `nome`, `descricao`, `id_por_nome`), `habilidades.HABILIDADES` (+ `id_por_nome`), `inimigos.INIMIGOS` + `criar_inimigo(id)`, `moedas` (moeda única PO, `formatar(valor)`). Conteúdo novo entra aqui, não nos módulos de lógica.
- `core/entidades.py` — `Personagem` (`receber_dano`, `curar`), `Jogador` (`genero`, `inventario {item_id: qtd}`, `dinheiro` em PO, `progresso`, XP, `to_dict`/`from_dict` com migração de formatos antigos), `Inimigo` (`chamado(forma, maiuscula)` → "o Lobo"/"uma Figura Sombria"/"Heitor" e `flexao(m, f)`: use nos textos, nunca "O(A)"; catálogo: `genero`, `nome_proprio`, `msg_entrada`).
- `core/combate/` — pacote: `regras.py` (contas puras), `roteiro.py` (eventos/modificadores/fuga), `luta.py` (laço interativo, uma função por ação, `mostrar_status`); o `__init__` reexporta tudo, importe de `core.combate`. `iniciar_combate(heroi, inimigo, batalha_tutorial, emboscada)` → `"vitoria" | "derrota" | "fuga" | "inimigo_fugiu"`. Regras puras (sem I/O, aceitam `rng`): `rolar_dano` (±15%, crítico ×1,5), `golpear(atacante, alvo, valor, ignorar_defesa, reducao)`, `defender`, `escolher_acao_inimigo` (sorteio por peso) e `executar_acao_inimigo`. Inimigos têm `acoes` (em `INIMIGOS`: `peso`, `multiplicador`, `ignorar_defesa`, `intencao`, `golpe`; sem ações → `ACAO_PADRAO`); a intenção da próxima ação aparece no turno anterior. Mitigação percentual em `Personagem.receber_dano` (`CONSTANTE_DEFESA`, mínimo 1); `chance_critico` por classe. Elementos `fisico/fogo/sombra`: `afinidades` do inimigo multiplicam o dano (`golpear(..., elemento)`); "Analisar" gasta o turno e revela. Habilidades escalam com atributo (`ataque` ou `poder` = mana máx. // 2) via `valor_habilidade`/`usar_habilidade`. Status em `personagem.status {id: turnos}` (só no combate): `sangramento` (`sangrar`, fim da rodada) e `atordoado` (`perde_a_vez`); ações com `status` aplicam, Defender bloqueia; o turno do inimigo é `resolver_turno_inimigo`. Lutas do roteiro (campos opcionais em `INIMIGOS`, ver docstring de `inimigos.py`): `eventos` por turno (`a_cada`/`turno`/`vida_abaixo`, `aviso` no turno anterior, efeito `expor` = defesa 0 na rodada) via `iniciar_turno`/`avisos_do_turno`/`encerrar_rodada`; `modificadores` ativados por flag do progresso (`aplicar_modificadores`); `foge_com` → resultado `"inimigo_fugiu"`; ação com `roubar` (Defender evita; `inimigo.itens_roubados`). Itens `tipo: "dano"` (Óleo Solar) só em combate: `usar_item_de_dano`.
- `tools/simular.py` — simula N combates sem interação (taxa de vitória, HP restante, turnos). Use para calibrar balanceamento: `python tools/simular.py --help` (estratégias `atacar`, `defensiva`, `reativa`; `--acessorio`, `--habilidade` faz o herói usar a habilidade que rende mais). `tools/cenarios_cap1.py` roda os 9 cenários do Cap. 1 (anel × Bastião) em sequência; números em `docs/BALANCO_CAP1.md`.
- `core/cenas/` — cenas `cena_<id>(heroi) -> proximo_id` em `masmorra.py`, `floresta.py`, `cabana.py` (§1.3; destino em `progresso["bastiao"]`: `misericordia`/`pocao`/`abandonado`), `bosque.py` (§1.4: bosque e fogueira de Elara), `ponte.py` (§1.5: Arconte, Heitor, fim do Cap. 1; `fim_capitulo_1` provisória até o Cap. 2); utilitários em `comum.py`. `__init__.py` tem o registro `CENAS {id: função}`, `CHECKPOINTS`, `FINAIS` e `iniciar_exploracao` (autosave ao entrar num checkpoint). Cena nova: crie a função no arquivo da área e registre em `CENAS`.
- `core/save.py` — `savegame.json` na pasta do jogo; `VERSAO_SAVE = 3`, migrações em `_MIGRACOES` (`migrar_v1_para_v2`, `migrar_v2_para_v3`); `carregar_jogo()` → `(heroi, sala)` ou `(None, None)`, levanta `SaveCorrompidoError`. Mudou o formato? Suba a versão e adicione uma migração + fixture em `tests/fixtures/`.
- `core/habilidades.py` — regras (`motivo_bloqueio`, `aprender`) e menu da árvore. Dados em `core/dados/habilidades.py`: `RAMOS` (lâmina, chama, vigília) × 3 níveis; cada habilidade tem `ramo`, `nivel`, `requisito`; aprender custa `nivel` PH.
- Equipamento: `heroi.equipamento {slot: item_id}` com slots `itens.SLOTS` (arma, armadura, acessório); `equipar(id)` tira do inventário e devolve o anterior a ele, `desequipar(slot)`, `possui(id)` (inventário ou equipado). Itens `tipo: "equipamento"` têm `slot` e `bonus {ataque|defesa|mana_maxima}`; `oculto` = bônus que só vale com uma flag em `progresso` (o anel: `anel_revelado`). `mana_maxima` é property (base + bônus). Pilhas limitadas por `pilha_max` (padrão `PILHA_PADRAO`); `adicionar_item` devolve quantos couberam.
- `core/ui.py` — toda entrada/saída: `narrar`, `mostrar`, `ler`, `escolher(titulo, opcoes) -> chave`, `pausar`, `limpar`, `cabecalho`, `g`. Testes injetam I/O com `ui.configurar_io(entrada, saida)`. Todos os módulos usam `ui`: não chame `print`/`input` direto.
- `core/narrativa.py` — Fragmentos de Memória (catálogo `core/dados/fragmentos.FRAGMENTOS`, IDs em `progresso["fragmentos"]`): `obter_fragmento(heroi, id)` registra + flashback (só na 1ª vez), `perder_fragmento`, `total_fragmentos`, `final_3_liberado`; flashbacks usam `{Arquiteto}`/`{arquiteto}` (gênero resolvido em `texto_flashback`). `dialogo_limitado(heroi, titulo, perguntas, limite, interlocutor, ao_perguntar)` → IDs escolhidos (cada pergunta: `id`, `texto`, `resposta` str/lista/função, `flag`, `efeito`). `iniciar_capitulo(heroi, numero, nome)` grava `progresso["capitulo"]` e mostra a tela de título.
- `core/loja.py` — Colecionador: estoque em `core/dados/loja.py`, comprados em `progresso["loja_comprados"]`; some do hub com a flag `cabana_concluida` (marcada ao sair da cabana).
- `core/historia.py` (`introducao` → `(nome, genero)`), `core/menu.py`, `core/utils.py` (`escrever_texto`).
- Progresso da história: flags em `heroi.progresso` (dict salvo no save).
- Testes em `tests/` (`test_dados`, `test_entidades`, `test_combate`, `test_combate_roteiro`, `test_save`, `test_ui`, `test_progressao`, `test_narrativa`, `test_prologo`, `test_cabana`, `test_bosque`, `test_ponte`).

## Convenções
- Código, nomes e textos em **português do Brasil**.
- O jogador escolhe o gênero do protagonista: texto que se refere a ele(a) nunca tem gênero fixo. Use `ui.g(heroi, "o Arquiteto", "a Arquiteta")` dentro de f-strings (passe a expressão inteira, com artigo). Lê `heroi.genero` (`"masculino"`/`"feminino"`; sem o atributo, vale masculino).
- Todo dano passa por `receber_dano` (nunca altere `vida` diretamente).
- Saves antigos devem continuar carregando (use `.get()` com valor padrão / migração).
- Não adicione dependências sem perguntar.
- Sem comentários do tipo `# NOVO` / `# ATUALIZADO`: o histórico fica no git.
