# O Despertar — Relatório de Análise Técnica e de Design

> Data: 05/12/2026 · Base analisada: commit `3efe471` (13 arquivos, ~1.800 linhas)
> Este documento é para **leitura única**. Para o trabalho do dia a dia, use `docs/ROADMAP.md`.
> Não peça ao Claude para reler este arquivo em toda sessão: ele é longo e gasta tokens à toa.

---

## 1. Resumo executivo (a versão sincera)

**O que está bom de verdade:**
- O projeto **funciona e tem um ciclo completo**: menu → introdução → combate → exploração → loja → acampamento → save/load. Muita gente que começa um RPG em Python não chega até aqui.
- A **escrita narrativa é o ponto mais forte**. O gancho (amnésia + bilhete da Elara + "Encontre o farol" + "cobaia #402" + "ativem as Sombras") é eficiente, cria mistério em poucas linhas e dá ao jogador um objetivo claro.
- Há **bons instintos de design**: a estátua do corvo segurando um farol, que ecoa o bilhete; o mercador que diz "essa relíquia não pertence a você"; a "Figura Sombria" que só ganha nome depois de analisada; a furtividade contra a emboscada. São boas sementes.
- O sistema de `progresso` (flags num dicionário salvas com o herói) é simples e **correto como ideia**. Muitos projetos amadores erram justamente nisso.
- Save com `to_dict`/`from_dict` e `.get()` com valores padrão para saves antigos: isso já é pensar em **compatibilidade de save**, o que é maduro.

**O que precisa ser dito com franqueza:**
1. **O combate não tem decisões.** É determinístico (dano fixo, sem variação, sem erro, sem crítico) e o inimigo sempre ataca do mesmo jeito. A estratégia ótima é "atacar até ganhar e curar se estiver baixo". Para um RPG, esse é o problema de design número 1.
2. **A arquitetura não aguenta escalar.** Conteúdo (texto, inimigos, itens) e lógica estão misturados; `exploracao.py` tem 779 linhas com um `if/elif` gigante. Com mais 2 ou 3 áreas no mesmo padrão, o arquivo passa de 2.500 linhas, fica caro de manter e **caro em tokens** para cada sessão de IA.
3. **Há 3 bugs confirmados** (reproduzidos por script nesta análise) e vários menores. Um deles fecha o jogo (crash) e faz perder o progresso não salvo.
4. **O roadmap do README está na ordem errada para um projeto deste tamanho.** Áudio, visual e outras plataformas aparecem antes de ter um *core loop* divertido e um Ato 1 completo. Discordo dessa prioridade (detalhes na seção 6).
5. **Zero testes.** O README cita testes como melhoria futura, e aí eu **concordo**: é a melhoria com melhor custo-benefício da lista e deveria vir logo.

**Veredito:** é um bom projeto de aprendizado que está **exatamente no ponto em que precisa refatorar antes de crescer**. Se você continuar adicionando conteúdo no padrão atual, cada nova área vai custar mais do que a anterior. Se refatorar agora (umas 3 a 4 sessões curtas), o custo de cada área nova cai bastante.

---

## 2. Inventário do que existe

| Sistema | Arquivo | Estado | Observação |
|---|---|---|---|
| Menu principal | `menu.py` | ✅ Funcional | Simples, adequado |
| Introdução | `historia.py` | ✅ Funcional | Boa escrita; não dá para pular |
| Entidades | `entidades.py` | ✅ Funcional | Mistura dados, regras e exibição (`print`) |
| Dinheiro (4 moedas) | `entidades.py` | ⚠️ Complexo demais | Ver 4.4 |
| XP / Level | `entidades.py` | ✅ Funcional | Curva ×1.5; restaura tudo ao subir de nível |
| Combate | `combate.py` | ⚠️ Funcional, raso | Sem decisões reais; 1 bug |
| Habilidades | `habilidades.py` | ⚠️ Lista, não árvore | 3 skills, 1 PH cada, sem pré-requisitos |
| Exploração | `exploracao.py` | ⚠️ Funcional, monolítico | 9 cenas, 2 bugs |
| Loja | `loja.py` | ✅ Funcional | Itens fixos no código |
| Save/Load | `save.py` | ⚠️ Frágil | 1 slot, sem tratamento de erro, sem versão |
| Testes | — | ❌ Inexistente | |

**Conteúdo jogável:** Prólogo (masmorra: 5 salas, 2 combates, 1 enigma) + início da floresta (mercador, acampamento, 1 encontro com o lobo). Estimo **10 a 15 minutos de jogo**, boa parte disso esperando o efeito de máquina de escrever.

---

## 3. Bugs encontrados

### 3.1 Confirmados por execução (script de reprodução)

| # | Gravidade | Onde | Problema |
|---|---|---|---|
| B1 | 🔴 **Crítico** | `exploracao.py:409` | No portão, escolher um número de item maior que o inventário gera `IndexError` e **fecha o jogo**. O progresso não salvo se perde. Falta checar os limites do índice (`usar_item` já faz isso; o enigma não). |
| B2 | 🟠 Alto | `combate.py:395-397` | Usar um item **não consumível** em combate (anel, dente, chave) mostra "você não pode usar" mas **gasta o turno** e o inimigo ataca. Confirmado: o herói terminou com 60 HP em vez de 70. |
| B3 | 🟡 Médio | `exploracao.py:764-766` | `cena_superficie` mostra "FIM DO PRÓLOGO – Pressione ENTER para **voltar ao menu**", mas a linha 766 sobrescreve o retorno e manda para a floresta. Mensagem e comportamento se contradizem. |

### 3.2 Encontrados por leitura (alta confiança)

| # | Gravidade | Onde | Problema |
|---|---|---|---|
| B4 | 🟡 Médio | `combate.py:464` | Toda vitória diz "se desfaz em uma **pilha de ossos**", inclusive contra o lobo e a aberração de lodo. A mensagem de vitória precisa vir do inimigo. |
| B5 | 🟡 Médio | `exploracao.py:367-375`, `588-589`, `615-620` | `escrever_texto` dentro de `while True`: toda vez que o jogador volta ao menu da cena (por exemplo, depois de ler a inscrição), a descrição inteira é **redigitada letra por letra**. Fica cansativo rápido. |
| B6 | 🟡 Médio | `exploracao.py:778` / `main.py` | Morrer na exploração volta ao menu **sem tela de Game Over** (ela só existe para o primeiro combate, em `main.py`). |
| B7 | 🟡 Médio | `save.py:27` | Save corrompido ou incompleto → `json.load`/`data["level"]` geram exceção e o jogo fecha. Não há `try/except` nem número de versão no save. |
| B8 | 🟢 Baixo | `exploracao.py:272` | A queda da escada faz `heroi.vida -= dano` direto, sem passar por método, então a vida pode ficar negativa. Se o herói chegar ali com ≤5 HP, o loop termina em silêncio. |
| B9 | 🟢 Baixo | `combate.py:328` | Magia altera `inimigo.vida` diretamente, sem passar por `receber_dano`. Funciona, mas quebra o encapsulamento: qualquer regra futura (escudo, resistência, evento "ao receber dano") será ignorada pela magia. |
| B10 | 🟢 Baixo | `save.py:5` | `savegame.json` usa caminho relativo ao diretório atual. Rodando de outra pasta, o save vai para outro lugar e "some". |
| B11 | 🟢 Baixo | `habilidades.py` + save | Habilidades são salvas **pelo nome com acento** (`"Fôlego Renovado"`). Se você renomear uma skill, saves antigos quebram com `KeyError` no combate. Use IDs estáveis (`"folego_renovado"`). |
| B12 | 🟢 Baixo | `combate.py` | O inimigo continua "Figura Sombria" mesmo quando a narração já disse o nome dele (`[Lobo Corrompido]`). É incoerente. |

---

## 4. Análise técnica (arquitetura e código)

### 4.1 Estrutura geral
A separação em `core/` por assunto é um bom começo. O problema está **dentro** dos módulos:

- **Conteúdo misturado com lógica.** Estatísticas de inimigos estão espalhadas pelas cenas (o lobo é definido **duas vezes**, nas linhas 659 e 690, com valores idênticos copiados). Itens são dicionários literais criados em vários lugares (`{"nome": "Poção de Cura", "tipo": "cura", "valor": 50}` aparece em 2 arquivos). Para balancear o jogo hoje você precisa procurar números no meio de texto narrativo.
- **Despachante `if/elif` de cenas** (`iniciar_exploracao`). Cada cena nova exige mexer em 2 lugares. O padrão é trocar por um **registro** (`CENAS = {"bifurcacao": cena_bifurcacao, ...}`), o que permite `CENAS[sala_atual](heroi)`, e dividir as cenas por área (`cenas/masmorra.py`, `cenas/floresta.py`).
- **`print`/`input`/`time.sleep` espalhados por tudo**, inclusive dentro de `Jogador.mostrar_inventario`. Consequências: (a) não dá para testar sem gambiarra (precisei substituir `input`, `time.sleep` e `os.system` para reproduzir os bugs); (b) migrar para web, GUI ou Textual no futuro vai exigir reescrever quase todo arquivo. A solução é uma **camada de UI fina** (`core/ui.py`) com `narrar()`, `escolher(opcoes)`, `pausar()`, `limpar()`, por onde passa toda entrada e saída. É a refatoração com maior retorno do projeto.
- **Código duplicado:** a tela de status existe idêntica em `combate.py` e em `exploracao.py`; o bloco "entregar XP e imprimir mensagens" se repete 3 vezes; o padrão de cabeçalho `"=" * 45` aparece dezenas de vezes.

### 4.2 Modelagem de dados
- Itens como dicionários soltos e não empilháveis: 5 poções viram 5 linhas no inventário. Recomendo **catálogo de itens por ID** + inventário como `{"pocao_cura": 3}`.
- `Personagem.receber_dano` é o único ponto de entrada de dano. Isso está certo; só precisa ser respeitado sempre (B8, B9).
- `Inimigo` não tem comportamento, só números. Para o combate evoluir, o inimigo precisa de algo como uma lista de ações ou uma função de decisão.

### 4.3 Save
Bons fundamentos (`to_dict`, `.get()` com valores padrão). Falta: **campo `versao`** e uma função de migração, `try/except` ao carregar, caminho absoluto (`Path(__file__).parent`), confirmação antes de sobrescrever e **autosave em checkpoints**. Hoje, quem morre sem ter salvo manualmente perde tudo, e jogador de RPG de texto não espera isso.

### 4.4 Sistema de dinheiro — aqui eu discordo da abordagem
Quatro moedas (cobre/prata/ouro/platina) com conversão automática dão **complexidade sem jogabilidade**: o jogador nunca toma uma decisão por causa das denominações, e `gastar_dinheiro` tem 30 linhas com lógica de troco propensa a bug. Recomendação: **guardar um único inteiro em cobre** e só *exibir* em denominações (`1 PO 3 PP 5 PC`). Você mantém o sabor de fantasia e elimina a complexidade. Só mantenha as moedas separadas se elas forem virar mecânica (câmbio, moedas regionais), e eu não recomendo.

### 4.5 Qualidade de código
- Nomes em português e consistentes: ótimo para o projeto.
- Comentários do tipo `# NOVO:`, `# <-- ATUALIZADO`, `# AGORA APONTA PARA A NOVA CENA!` são **histórico de mudança**, e o lugar disso é o git. Com o tempo viram ruído e consomem tokens a cada leitura. Recomendo remover na refatoração.
- Mensagens de commit vagas ("Atualiza jogo RPG Despertar"). Com o roadmap por fases, use `fase-1: corrige crash no enigma do portão` e afins. Ajuda você e a IA a se orientar pelo `git log` sem ler código.
- Ferramentas: adicionar `pytest` e um formatador/linter (`ruff`) custa 10 minutos e pega erro bobo cedo.

### 4.6 Plataforma/terminal
- `os.system("cls")` funciona; ANSI (`\033[2J\033[H`) é mais rápido e portátil, mas não é prioridade.
- Acentos/emoji: no console real do Windows com Python 3.14 funciona. Quando a saída é redirecionada (teste, pipe), o texto sai corrompido (`PORT�O`). Um `sys.stdout.reconfigure(encoding="utf-8")` no `main.py` resolve.

---

## 5. Análise de game design

### 5.1 Core loop
Hoje o loop é: **ler → escolher entre 2 e 4 opções → (às vezes) combater → receber loot**. As escolhas de exploração são boas, mas **quase nenhuma tem consequência**: ler o diário, vender ou não o anel e a furtividade não mudam nada adiante. O jogador percebe isso rápido. A ideia de "pagar" escolhas antigas mais tarde (o anel vendido reaparece com o mercador como antagonista, o diário lido destrava uma fala) é o que faz um RPG de texto parecer vivo. **A semente já está plantada (anel, diário); falta colher.**

### 5.2 Combate — o maior problema de design
Simulei mentalmente os três combates:
- Esqueleto (50 HP, ATQ 10): herói com 15 de ataque vence em 4 turnos e toma exatamente 30 de dano. **Sempre.** Não há variação nenhuma.
- Aberração (75 HP, ATQ 12, DEF 2): com espada, vence em 5 turnos e toma 48. Sem espada, toma 60. Com a queda da escada e sem poção, termina com ~5 HP. Aqui há tensão, mas é tensão de *conta*, não de decisão.
- Lobo (lvl 2 do herói): 3 turnos, trivial.

Problemas estruturais:
1. **Determinismo total**: o resultado é conhecido antes de começar. Pouca variação (±15%) e chance de crítico já ajudam muito.
2. **Defesa subtrativa** (`dano - defesa`): quando a defesa chega no ataque, o dano vira **0** e o personagem fica imortal. Com mais armaduras isso quebra o jogo. Use mitigação percentual (`dano * 100/(100+def)`) ou dano mínimo de 1.
3. **Inimigo sem intenção**: ele sempre "ataca". Inimigos precisam de padrões: o lobo morde e às vezes uiva (buff no próximo turno); a aberração se regenera na água. O jogador precisa *ler* o inimigo e reagir. Isso é o que transforma combate em decisão.
4. **"Analisar" é ação livre e sem custo**, então é sempre correto usar, e nem é decisão. Sugestão: custar o turno, mas revelar **fraquezas** (ex.: a aberração é fraca a fogo, o que dá sentido à Chama Sombria).
5. **Falta "Defender"**: com intenções telegrafadas ("o lobo se prepara para saltar..."), defender vira uma escolha real.
6. **Magia com dano fixo (25) não escala**: no nível 5 ela é inútil. As habilidades devem escalar com algum atributo.
7. **Fuga 50% fixa**: aceitável, mas poderia depender de atributo/inimigo.

### 5.3 Progressão
- Subir de nível dá +20 HP, +10 MP, +2 ATQ e 1 PH. A cura total ao subir de nível é generosa, mas é escolha legítima de design.
- A curva ×1,5 (100, 150, 225, 337, 506...) está boa para um jogo **sem grind** (encontros fixos). Mas aí cada encontro do jogo precisa ser planejado numa **planilha de XP** para que o jogador chegue no nível certo a cada chefe. Hoje isso não é feito.
- **A "árvore de habilidades" é uma lista de 3 itens** de 1 PH cada. Não é árvore. O ideal: 3 ramos (Lâmina / Sombra / Vitalidade) com pré-requisitos e uma escolha que **exclui** outra ou custa caro. Escolha com custo de oportunidade é o que dá identidade ao build.
- Não há atributos primários (Força/Agilidade/Intelecto). Não é obrigatório, mas daria sentido a "Requer sorte/agilidade" na escada, que hoje é só texto.

### 5.4 Economia
O dinheiro total obtível hoje é ~295 PC (2 PO só do anel). Há apenas 2 produtos. A economia ainda não existe como sistema, o que é normal nesta fase, mas deve ser desenhada junto com o conteúdo do Ato 1, não antes.

### 5.5 Ritmo e UX — problema subestimado
- `escrever_texto` a 0,03 s/caractere **sem como pular**, somado a `time.sleep(5)` no mercador e vários `sleep(3)`. Na segunda vez que você joga (e você, como dev, joga dezenas de vezes), isso irrita muito. Também deixa **seus próprios testes manuais lentos**. É prioridade alta: configuração de velocidade (0 = instantâneo) e/ou pular com ENTER.
- A introdução não pode ser pulada em "Novo Jogo".
- Não há tela de opções, autosave, múltiplos slots nem confirmação ao sobrescrever save.

### 5.6 Narrativa
Amnésia é um clichê, e **está tudo bem**: em RPG de texto é um clichê *funcional*, porque o jogador aprende o mundo junto com o personagem. A execução está acima da média. Riscos:
- **Falta uma "bíblia" da história** (quem é Elara, o que são as Sombras, o que é o Farol, quem fez o experimento, qual é o final). Sem saber o final, cada nova área é improvisada e os mistérios não se resolvem de forma coerente. **Escreva o final antes de escrever o meio.**
- "Fim da Atualização 1.1" dentro do jogo quebra a imersão. Use um marcador neutro ("Continua...").

---

## 6. Avaliação dos planos futuros (README) — onde concordo e onde discordo

| Plano do README | Opinião | Justificativa |
|---|---|---|
| Expandir combate, equipamentos, progressão | ✅ **Concordo, alta prioridade** | É o núcleo do jogo e hoje é o ponto mais fraco. |
| Mais escolhas e consequências | ✅ **Concordo, alta prioridade** | É o que diferencia RPG de texto de "livro com combate". |
| Ampliar inventário, lojas, itens | 🟡 **Concordo em parte** | Só depois do catálogo de itens por ID (refatoração). Sem isso, cada item novo aumenta a dívida técnica. |
| Testes automatizados | ✅ **Concordo, e deveria ser a próxima coisa** | Barato, protege a refatoração e permite simular balanceamento automaticamente. |
| Áudio e elementos visuais | ❌ **Discordo da prioridade** | Em jogo de terminal o retorno é baixo e o custo é alto (dependências, assets, portabilidade). No máximo: cores ANSI e arte ASCII nos momentos-chave. Áudio só se for para web/desktop. |
| Outras plataformas | 🟡 **Concordo com o objetivo, discordo do momento** | Sem a camada de UI (4.1), migrar é reescrever. Faça a camada de UI agora e a plataforma depois. Caminho mais barato: (1) executável com PyInstaller, (2) Textual (TUI bonita, roda no navegador com `textual-serve`), (3) só então web completa. |

**O que falta no roadmap do README:** bíblia narrativa, ferramenta de balanceamento, QoL (velocidade de texto, autosave) e **playtest com outras pessoas**. Seu jogo nunca vai ser tão claro para os outros quanto é para você.

---

## 7. Riscos do projeto

1. **Aumento de escopo** (risco nº 1 em projetos solo): querer áudio, visual, web e várias áreas ao mesmo tempo. Mitigação: o roadmap por fases com critério de "pronto".
2. **Dívida técnica composta**: cada área nova no padrão atual custa mais. Mitigação: Fases 1–3 antes de conteúdo novo.
3. **Custo de tokens crescente**: arquivos grandes e contexto difuso fazem cada sessão de IA ficar mais cara e mais propensa a erro. Mitigação: seção 8.
4. **Narrativa sem destino**: mistérios abertos sem resposta planejada. Mitigação: bíblia da história na Fase 5.
5. **Dois assistentes de IA (Copilot + Claude) editando sem uma fonte de verdade**: o `CLAUDE.md` e o `ROADMAP.md` servem de referência comum. Vale a pena apontar o Copilot para eles também (`.github/copilot-instructions.md`).

---

## 8. Estratégia de sessões e economia de tokens

Princípios (estão resumidos no `ROADMAP.md`):

1. **`CLAUDE.md` na raiz** é carregado automaticamente em **toda** sessão. Por isso precisa ser **curto** (< 60 linhas): arquitetura, convenções e fase atual. Nada de histórico.
2. **Uma sessão = uma tarefa do roadmap.** Ao terminar e fazer o commit, use `/clear` ou abra uma aba nova. Não reaproveite uma sessão longa para a próxima tarefa: o contexto acumulado é pago de novo a cada mensagem.
3. **Prompt de abertura padrão** (copie e cole):
   > `Tarefa 2.1 do docs/ROADMAP.md. Leia só os arquivos listados nela.`
   O Claude vai direto ao ponto, sem explorar o projeto inteiro.
4. **Diga quais arquivos ler.** "Analise o projeto" custa ~25k tokens; "veja `core/combate.py`" custa ~4k.
5. **Arquivos pequenos economizam tokens.** Quebrar `exploracao.py` (779 linhas) em áreas faz cada sessão de conteúdo ler ~150 linhas em vez de ~800. A refatoração se paga em tokens.
6. **Modelo certo para cada tarefa:** Opus para arquitetura e design de sistemas (Fases 2, 3 e 4); **Sonnet** para conteúdo, texto narrativo, testes simples e correções pontuais. Troque com `/model`. Isso pode reduzir bastante o custo das fases de conteúdo.
7. **`/compact`** se a sessão ficar longa no meio de uma tarefa; **`/clear`** entre tarefas.
8. **Atualize o roadmap ao fim de cada sessão** (marcar `[x]`) e faça o commit. A próxima sessão começa sabendo onde parou, sem precisar reler conversa antiga.
9. **Não peça relatórios gerais de novo.** Este documento já existe. Peça revisões pontuais ("revise o combate") quando precisar.
10. **Peça respostas curtas** quando quiser só o código ("sem explicação, só aplique").

---

## 9. Planejamento por fases

O detalhamento operacional (tarefas, arquivos, critério de pronto, sessão sugerida) está em **`docs/ROADMAP.md`**. Visão geral:

| Fase | Objetivo | Sessões | Modelo sugerido |
|---|---|---|---|
| 0 | Base de trabalho (CLAUDE.md, roadmap, pytest) | 1 | Sonnet |
| 1 | Corrigir bugs + QoL urgente (velocidade de texto) | 2 | Sonnet |
| 2 | Testes dos sistemas puros | 1 | Sonnet |
| 3 | Refatoração estrutural (UI, catálogos, cenas, save v2) | 4 | Opus |
| 4 | Combate 2.0 + progressão | 3–4 | Opus |
| 5 | Design do Ato 1 (bíblia + mapa + planilha de XP) | 1–2 | Opus |
| 6 | Conteúdo do Ato 1 (1 sessão por área) | 4–6 | Sonnet |
| 7 | Polimento, playtest e build distribuível | 2–3 | Sonnet |
| 8 | Plataforma (Textual/web), áudio/visual se ainda fizer sentido | — | decidir depois |

**Ordem não negociável (na minha opinião):** 1 → 2 → 3 antes de qualquer conteúdo novo. Fases 4 e 5 podem ser intercaladas. A 8 só depois de alguém de fora ter jogado o Ato 1 inteiro.
