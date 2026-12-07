# Roadmap — O Despertar

> Documento de trabalho. Cada sessão do Claude executa **uma tarefa** daqui.
> Análise completa (ler só uma vez): `docs/RELATORIO_ANALISE.md`.

## Como usar (economia de tokens)

1. Abra uma **sessão nova** (ou `/clear`) para cada tarefa.
2. Prompt de abertura: `Tarefa X.Y do docs/ROADMAP.md. Leia só os arquivos listados.`
3. Ao terminar: rode `pytest`, marque `[x]` aqui, faça commit `fase-X: <resumo>` e encerre a sessão.
4. Modelo: **[S]** = Sonnet (`/model sonnet`) · **[O]** = Opus. Use o indicado.
5. Sessão ficou longa no meio de uma tarefa? `/compact`. Nunca emende duas tarefas.

---

## Fase 0 — Base de trabalho
- [x] **0.1 [S]** Revisar `CLAUDE.md` e este roadmap; criar `requirements-dev.txt` (`pytest`, `ruff`), `tests/__init__.py`; adicionar `sys.stdout.reconfigure(encoding="utf-8")` no `main.py`. Commit dos docs.
  - Ler: `CLAUDE.md`, `main.py` · Pronto: `pytest` roda (0 testes) sem erro.

## Fase 1 — Bugs e QoL urgente
- [x] **1.1 [S]** Bugs B1, B2, B3, B4, B8, B9, B12 (ver relatório §3).
  - Ler: `core/exploracao.py` (linhas 361-470, 744-779), `core/combate.py`, `core/entidades.py`
  - Pronto: os 3 bugs confirmados não se reproduzem; vitória tem mensagem por inimigo (`Inimigo.msg_derrota`); dano sempre passa por método.
- [x] **1.2 [S]** Bugs B5, B6, B7, B10 + **velocidade de texto configurável** (`VELOCIDADE_TEXTO` global; 0 = instantâneo) + opção de pular a introdução.
  - Ler: `core/utils.py`, `core/save.py`, `main.py`, `core/exploracao.py` (só as cenas com `escrever_texto` dentro de `while`)
  - Pronto: descrição de cena não é redigitada no loop; Game Over em qualquer morte; save corrompido mostra aviso e não fecha o jogo.

## Fase 2 — Testes dos sistemas puros
- [x] **2.1 [S]** Testes `pytest` para: `receber_dano`, `ganhar_xp` (incluindo vários níveis de uma vez), dinheiro, `usar_item`, `to_dict`/`from_dict` (ida e volta), `carregar_jogo` com arquivo ausente/corrompido (usar `tmp_path`).
  - Ler: `core/entidades.py`, `core/save.py` · Pronto: ≥ 15 testes passando.

## Fase 3 — Refatoração estrutural  *(sem mudar a jogabilidade)*
- [x] **3.1 [O]** Criar `core/ui.py`: `narrar(texto)`, `escolher(titulo, opcoes) -> chave`, `pausar()`, `limpar()`, `cabecalho(titulo)`. Migrar `combate.py` e `menu.py` para usá-lo. Entrada/saída injetáveis para teste. Incluir o **helper de gênero**: `g(heroi, "Arquiteto", "Arquiteta")` ou marcação no texto (ex.: `"{o/a} Traidor{/a}"`). Escolher a forma mais simples e documentá-la no `CLAUDE.md`.
  - Ler: `core/utils.py`, `core/menu.py`, `core/combate.py` · Pronto: combate testável sem monkeypatch de `input`.
- [x] **3.2 [O]** Catálogos em `core/dados/`: `itens.py`, `inimigos.py`, `habilidades.py` com **IDs estáveis**. Inventário vira `{id: qtd}`. Dinheiro vira inteiro em cobre (exibição em PO/PP/PC). Remover `print` de `entidades.py`.
  - Ler: `core/entidades.py`, `core/habilidades.py`, `core/loja.py` · Pronto: nenhum dicionário de item/inimigo literal fora de `core/dados/`.
- [x] **3.3 [O]** Save v2: campo `versao`, atributo `genero` no `Jogador` (saves v1 entram como masculino), função `migrar_v1_para_v2`, caminho absoluto, autosave por checkpoint. Testar com o `savegame.json` atual (v1).
  - Ler: `core/save.py`, `core/entidades.py` (to/from_dict) · Pronto: save v1 antigo carrega corretamente; testes de migração.
- [x] **3.4 [O]** Quebrar `exploracao.py` → `core/cenas/{__init__,comum,masmorra,floresta}.py`. Registro `CENAS = {id: funcao}` no lugar do if/elif. Status e menu do personagem só em `comum.py`. Remover comentários `# NOVO`/`# ATUALIZADO`.
  - Ler: `core/exploracao.py` · Pronto: nenhum arquivo > 300 linhas; jogo completo jogável do início ao lobo.
- [x] **3.5 [S]** Atualizar `CLAUDE.md` (nova arquitetura) e o README (estrutura).

## Fase 4 — Combate 2.0 e progressão
- [x] **4.1 [O]** Fórmula de dano: variação ±15%, crítico (5–10%), mitigação percentual ou dano mínimo de 1. Ação **Defender**. Ferramenta `tools/simular.py`: roda N combates sem interação e imprime taxa de vitória e HP médio restante.
- [x] **4.2 [O]** IA de inimigo: cada inimigo tem uma lista de ações com pesos + **intenção telegrafada** ("O lobo se agacha, pronto para saltar..."). Lobo, Esqueleto e Aberração com 2 ações cada.
- [x] **4.3 [O]** Fraquezas/resistências (físico/fogo/sombra). "Analisar" passa a custar o turno e revela fraquezas. Habilidades escalam com atributo. Status: sangramento, atordoado.
- [x] **4.4 [O]** Árvore real: 3 ramos × 3 níveis com pré-requisitos; Poção de Mana; empilhamento de itens; slots arma/armadura/acessório (o **anel** pode virar acessório com efeito revelado mais tarde).
- [x] **4.5 [O]** Combate para o roteiro: **eventos por turno** (luz do Farol a cada 3 turnos, falas no meio da luta), **modificadores de inimigo vindos de flags** (Heitor "Em Guarda"), **itens de dano** (Óleo Solar), inimigo que **foge** com X% de HP e ação **Roubar** com aviso (Colecionador, Cap. 2).
- [x] **4.6 [O]** Sistemas narrativos: **Fragmentos de Memória** (contador + flashback, `BIBLIA.md` §Fragmentos), **diálogo com perguntas limitadas** (Bastião: escolher 2 de 4), tela de título de capítulo.
  - Pronto da fase: `simular.py` mostra que cada combate tem chance de derrota > 0 sem estratégia, e ~0 com estratégia correta.

## Fase 5 — Design narrativo (documentos)
- [x] **5.1 [O]** `docs/BIBLIA.md` (verdade da história, personagens, finais, fragmentos) + `docs/ROTEIRO.md` (jogo completo cena a cena) + `docs/IDEIAS_SEQUENCIA.md`.
- [x] **5.2 [O]** `docs/BALANCO_CAP1.md`: tabela de encontros do Prólogo e do Cap. 1 com XP, ouro e nível esperado (Heitor = nível 4); estoque e preços do Colecionador; status dos inimigos novos. Validar os 9 cenários (3 estados do anel × 3 destinos de Bastião) com `simular.py`.
  - Ler: `docs/ROTEIRO.md` §P e §1, `core/dados/*`

## Fase 6 — Conteúdo do Capítulo 1  *(1 sessão por item, sempre [S])*
- Ler por sessão: `docs/ROTEIRO.md` (**só a seção indicada**), `docs/BALANCO_CAP1.md`, `core/cenas/comum.py`, `core/dados/*`, o arquivo da área.
- Pronto por item: jogável, `simular.py` aprovando os encontros, flags 🚩 da seção implementadas.
- [x] **6.1** Ajustes do Prólogo e do hub (§P ✏️, §1.1 ✏️): **escolha de gênero** e revisão dos textos com gênero fixo, fragmentos #1 e #2, Ficha de Cobre, título do Capítulo 1, desaparecimento do Colecionador.
- [x] **6.2** Cabana de Bastião (§1.3). Ao sair, marcar `progresso["cabana_concluida"]` (faz o Colecionador sumir).
- [x] **6.3** Bosque dos Sussurros (§1.4).
- [x] **6.4** Ponte: Arconte + Heitor + fim do capítulo (§1.5).

## Fase 7 — Polimento e distribuição
- [x] **7.1 [S]** Cores ANSI (ou `rich`), arte ASCII nos momentos-chave, tela de opções, 3 slots de save, créditos.
- [ ] **7.2** **Playtest com 2–3 pessoas** (sem ajuda sua). Anotar onde travaram/entediaram → lista de ajustes.
- [x] **7.3 [S]** Build `.exe` com PyInstaller; release no GitHub.

## Fase 8 — Capítulos 2 e 3
- Repetir o ciclo **5.2 → 6** para cada capítulo (`ROTEIRO.md` §2, §3 e §F). Mecânicas novas: Eco que copia as habilidades do jogador, condutores do Arconte (escolha de alvo), visões da Câmara da Luz, os 3 finais.

## Fase 9 — Plataforma (decidir só depois do jogo completo)
- Opções em ordem de custo: Textual (+ `textual-serve` para navegador) → PyScript/Pyodide → reescrita web. Áudio só se a plataforma for gráfica.

---
**Estado atual:** Fases 3, 4, 5 e 6 concluídas; 7.1 e 7.3 feitas (7.2 aguarda o playtest): Capítulo 1 jogável até o fim (`fim_capitulo_1` provisória até o Cap. 2; próxima: 7.2) · `.exe` via `tools/build_exe.py` (release v0.1.0 no GitHub) · cores ANSI, arte ASCII, Opções persistentes, 3 espaços de save e créditos · moeda única (PO) · `core/combate/` dividido em `regras`/`roteiro`/`luta` · Balanço do Cap. 1 em `docs/BALANCO_CAP1.md`, validação com `tools/cenarios_cap1.py` · Última atualização: 07/12/2026
