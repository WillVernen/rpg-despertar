# Roteiro — O Despertar

> Roteiro cena a cena. **Em cada sessão, leia apenas a seção da área em que está trabalhando** (ex.: "ROTEIRO §1.3").
> A verdade por trás de tudo está em `docs/BIBLIA.md`. Números de balanceamento ficam nas tarefas de balanço do roadmap, não aqui.
> Legenda: 🔀 escolha · ⚔️ combate · 🧩 fragmento de memória · 🚩 flag salva em `heroi.progresso` · ✅ já implementado
> **Gênero:** o protagonista é escrito no masculino aqui só como referência. Na implementação, toda palavra com gênero referente a ele (Arquiteto, Traidor, fugitivo, "o #402", herói...) usa a variante escolhida pelo jogador.

---

## §P — PRÓLOGO: O Santuário Cinzento ✅ *(ajustes marcados com ✏️)*

### §P.1 A cela ✅
Acorda sem memória; bilhete de Elara ("Eles sabem que você acordou... Encontre o farol."). ⚔️ Esqueleto (tutorial, sem fuga).
- ✏️ 🔀 **Escolha de gênero**, de forma narrativa: antes do bilhete, o herói vê o próprio reflexo numa poça d'água e o jogador escolhe quem vê ali (homem/mulher). Em seguida lê o nome no bilhete. 🚩`genero` (atributo do `Jogador`, não flag)
- ✏️ Revisar os textos atuais do prólogo com gênero fixo (ex.: o diário: "as memórias residuais **o** tornam perigoso", "Se **ele** tentar chegar ao Farol").
- ✏️ A mensagem de vitória deve ser do esqueleto ("se desfaz em ossos"), não genérica.

### §P.2 A Bifurcação de Pedra ✅
Porta de madeira × escadaria espiral. Estátua: **corvo segurando um farol**.
- ✏️ 🧩#1 Ao pegar o **Anel com Emblema Apagado**, descrever o emblema: um corvo gasto, quase ilegível. Flashback: *"Mãos enluvadas colocam o anel no seu dedo. Uma voz grave: 'Vigie, para que eles possam esquecer.'"* 🚩`anel_obtido`

### §P.3 Alojamento dos Guardas ✅
Espada Curta de Ferro. Diário: Cobaia #402, Soro do Esquecimento, "ativem as Sombras".
- ✏️ 🧩#2 Na primeira leitura, flashback: *"Uma mulher de jaleco cinza se debruça sobre você, chorando. 'Me perdoe. Acorde antes deles.'"* (é Elara). 🚩`diario_lido`

### §P.4 Escadaria ✅ · §P.5 Salão Alagado e Portão dos Observadores ✅
⚔️ Aberração do Lodo (sem fuga) → Olho de Safira → portão.

### §P.6 A Superfície ✅
- ✏️ Trocar "FIM DO PRÓLOGO – voltar ao menu" por uma tela de título: **CAPÍTULO 1 — A FLORESTA OBSCURA**, e seguir direto (corrige o bug B3).

---

## §1 — CAPÍTULO 1: A Floresta Obscura

### §1.1 Início da Floresta (hub) ✅ *(ajustes ✏️)*
- **Fogo de Acampamento:** descansar e salvar ✅.
- **O Colecionador** ✅. ✏️ Estoque ampliado (Poção de Mana + 1 armadura média; preços na tarefa de balanço).
- 🔀 **Dilema do Anel** (só se 🚩`anel_obtido`). Ao comprar o anel por 2 PO, ele entrega uma **Ficha de Cobre com um olho gravado**: *"Um recibo. Volte e eu lhe faço um preço especial... hehehe."* A ficha é como as Sombras rastreiam o herói. 🚩`anel_vendido`
- ✏️ Depois que o herói sai da cabana (§1.3), o Colecionador **desaparece** do hub. Só resta o pano vazio e uma pena de corvo. Não é possível vender o anel depois disso.

### §1.2 Trilha — A Patrulha ✅
⚔️/🔀 Lobo Corrompido: furtividade (50%, sem loot) × emboscada (ataque inicial).

### §1.3 A Cabana de Bastião *(decisão crítica)*
Cabana semidestruída na névoa. **Bastião**, ex-guarda do Santuário, ferido, com as veias escurecendo.

**Abertura (obrigatória, vale para todos os jogadores):**
> "Você... o fugitivo. A #402. Elara conseguiu, então."
Garante que todo jogador saiba que é a Cobaia #402, mesmo quem pulou o diário.

**Se 🚩`anel_vendido`:** Bastião vê a ficha no inventário e entra em pânico:
> "Jogue isso fora! É a marca do Colecionador... Ele vende para as Sombras. Agora eles sabem onde você está."
Opção de descartar a ficha (é tarde demais, mas o gesto importa). 🚩`sombras_alertadas`

**Perguntas com tempo:** a infecção avança a cada pergunta. O jogador escolhe **2 de 4**:
| Pergunta | Resposta | Efeito |
|---|---|---|
| "Que lugar era aquele?" | O **Santuário Cinzento**. Prisão e laboratório. "Lá eles tiram de você o que dói. E depois tiram o resto." | lore |
| "Quem é Elara?" | Pesquisadora-chefe. Sabotou a instalação para te soltar antes da limpeza terminar. "Não sei o que ela ganha com isso." | lore + 1ª pista sobre Elara |
| "Você me conhece?" | Com anel: reconhece o sinete dos **Vigilantes do Farol**; "você era da cúpula". Sem anel: "Seu rosto... não. Impossível." Anel vendido: "Ele tinha um anel igual ao seu dedo... era seu?" | revela os Vigilantes |
| "Você tem família?" | "Uma filha. **Nina**. Ela tinha os olhos da mãe..." (ele sorri pela única vez) | 🚩`nome_nina` (vital no Cap. 2) |
Ele também menciona o **Arconte** em qualquer resposta sobre o Santuário: "O Arconte nunca deixa ninguém ir embora."

Bastião entrega a **Chave de Ferro** (portão da ponte). 🔀 **O destino de Bastião:**
1. **Misericórdia:** ele morre humano. Recompensas: **Amuleto do Vigia** (acessório, +10 MP máx.) e o **Mapa do Bosque** (atalho que evita o Caçador e leva a um baú com 2 Poções de Mana). 🧩#3 Flashback: Bastião jovem batendo continência: *"Às suas ordens, Arquiteto."* 🚩`bastiao=misericordia`
2. **Gastar 1 Poção de Cura:** a transformação é retardada. Ele entrega o **Frasco de Óleo Solar** (item de dano massivo contra criaturas das Sombras) e fica para trás segurando os monstros. Custo real: o destino dele no Cap. 2 depende de 🚩`nome_nina`. 🚩`bastiao=pocao`
3. **Pegar a chave e partir:** ao sair, um uivo desumano. Ele vira a emboscada do Bosque (§1.4). Luta difícil, mas recompensa pragmática: muito XP e a **Couraça do Guarda** (melhor armadura do capítulo). Nenhum fragmento. 🚩`bastiao=abandonado`

### §1.4 O Bosque dos Sussurros
A parte mais densa da floresta. As vozes entre os troncos são **memórias soltas**: frases de desconhecidos ("...não conte ao papai...", "...foi minha culpa...").
- ⚔️ **Espectro da Névoa** (nível 3): uma memória descartada que ganhou forma. Alta defesa física, **fraco contra magia**. Vencível só no físico, mas devagar.
- ⚔️ **Caçador Corrompido** (nível 3): ex-guarda; ágil; causa **Sangramento** (2 turnos). Evitado com o Mapa do Bosque.
- ⚔️ Se 🚩`bastiao=abandonado`: **Bastião, o Oco**. Emboscada; a primeira fala dele ainda é humana: "Por que... você me deixou...?"
- **A fogueira de Elara** (recém-apagada): **ponto de descanso e save** antes da ponte. Bilhete preso a uma árvore por uma adaga:
  > *"O Farol não é um lugar seguro, mas é o único jeito de desligar o que eles começaram. Se eu não estiver na ponte, siga a luz — mas não confie no que ela mostrar."*
- 🧩#4 Examinar a adaga (opcional): o cabo tem o corvo dos Vigilantes e as suas iniciais. Flashback: *"Você entrega esta adaga a alguém. 'Se eu esquecer quem sou, use isto para me lembrar.'"*

### §1.5 A Ponte da Península *(clímax)*
Ponte de pedra sobre um abismo de névoa. O feixe do Farol varre a ponte. Na entrada, a bainha da adaga de Elara caída, com sangue. Ela esteve aqui e não está mais.

**O Arconte aparece.** No meio da ponte, ao lado de **Heitor Cinzalume**, está uma figura alta de túnica cinza cuja pele brilha por dentro como um filamento. É uma projeção do **Arconte Solano**, que vem do Farol.
- O Arconte chama o protagonista **pelo nome que o jogador escolheu**, com ternura de mentor:
  > "[Nome]. Você sempre foi o mais teimoso dos meus alunos. Eu lhe dei paz. Por que voltou para buscar a dor?"
- 🔀 Resposta do jogador (só sabor; ecoa no Cap. 3): "Eu quero a verdade." / "Quem é você?" / silêncio.
- Se 🚩`sombras_alertadas`: "O Colecionador foi pontual, como sempre."
- O Arconte se retira:
  > "O Farol precisa de mim mais do que você. Heitor, ele é seu. Você esperou tempo suficiente."
  A projeção se desfaz na luz do feixe.

**Heitor fala:** ele não usa "Cobaia #402".
> "Então o soro falhou... Você voltou para terminar o que começou, **Traidor**? Meus homens ainda gritam na névoa. Todos os dias."

⚔️ **Chefe: Heitor Cinzalume, o Sentinela da Ponte** (nível 4). Alabarda pesada e lanterna de fogo negro.
- **A Luz do Farol:** a cada 3 turnos o feixe varre a ponte, com aviso no turno anterior ("o feixe se aproxima..."). Nesse turno a **Defesa de Heitor cai a 0**.
- Se 🚩`sombras_alertadas`: Heitor começa **Em Guarda** (+ataque). A mensagem diz por quê: "Ele estava esperando por você."
- O Óleo Solar causa dano massivo.
- Uma fala no meio da luta (por volta de 50% de HP): "Você desenhou esta ponte. Lembra? Claro que não."

**Desfecho:** Heitor cai de joelhos. 🔀 *Acabar com ele* × *Ouvir*.
- 🧩#5 **Ouvir:** "Você jurou que a comporta era segura... Eu acreditei em você." Ele se desfaz em cinzas. *(Prepara a revelação do Cap. 2.)* 🚩`ouviu_heitor`

Recompensas: **Chave da Base do Farol** e **Espada Longa de Aço**. O herói dá o primeiro passo em direção à torre e a luz branca do topo se apaga e acende em **vermelho-sangue**. Ao longe, um sino. Começa o expurgo.
**[FIM DO CAPÍTULO 1]**

---

## §2 — CAPÍTULO 2: A Subida
*Relógio narrativo:* a luz vermelha é o **expurgo**. O Farol começou a queimar a névoa **e os Esvaziados**. É preciso subir antes que a vila seja consumida. É urgência narrativa, não um timer real.

### §2.1 A Vila dos Faroleiros (hub)
Vila de pedra ao pé do Farol. Os moradores são **Esvaziados**: varrem a mesma calçada, servem chá a cadeiras vazias. Não sofrem nem reagem.
- **Elara, enfim.** Está escondida numa casa de pescadores, com o braço ferido (o sangue da ponte). Primeiro encontro cara a cara. Ela é calorosa, prática e urgente, e **desconversa** sempre que o assunto é Teo ou a comporta. *(2ª pista sobre Elara.)*
- **Teo:** um Esvaziado jovem que cantarola sempre a mesma canção. Elara o observa de longe e não explica. 🧩#6 Na 3ª conversa, o herói reconhece a canção. Flashback: *"Você assina um formulário. Do outro lado do vidro, um garoto canta. 'Procedimento autorizado. Arquiteto.'"* (Foi você quem autorizou a extração de Teo.)
- **O Colecionador** já está aqui, com sua banca (como chegou antes?). Loja do capítulo. Se 🚩`anel_vendido`, o anel está **exposto na banca** por um preço impossível.
- Fogueira e save.

### §2.2 O Arquivo (subsolo do Farol)
Galerias de estantes com milhares de frascos rotulados com nomes de pessoas. O conteúdo ainda **não** é explicado (é a revelação do Cap. 3); os rótulos dizem *"Programa de Alívio — doação voluntária"*.
- ⚔️ **Autômato Faroleiro** (construto; resiste a magia, fraco a dano físico pesado, o inverso do Espectro) e **Eco Errante** (versão mais forte do Espectro).
- 🧩#8 (opcional, exploração) **Sua própria ficha:** *"ARQUITETO. Extração total. Motivo: traição. Conteúdo encaminhado ao núcleo."* Flashback do julgamento.
- Enigma de acesso à escadaria (catalogar os frascos na ordem certa usando pistas dos rótulos).

### §2.3 A Escadaria das Memórias
A torre por dentro. Cada andar reproduz uma memória do Arquiteto; o Farol as projeta como cenário.
- **Andar da Construção:** você, mais jovem, desenhando o Farol ao lado de Solano. Ele sorri: "Ninguém nunca mais vai sofrer." 🧩#7 Enigma opcional: completar a planta (usa o que o jogador sabe do Farol).
- **O retorno de Bastião** (só se 🚩`bastiao=pocao`): ele aparece meio transformado bloqueando a escada.
  - Com 🚩`nome_nina`: opção "Pense na Nina, Bastião." Ele volta a si e segura a escada contra os Esvaziados que sobem: "Vai, Arquiteto. Desta vez, termine." 🧩#3 Flashback de continência. Ele fica para trás e o destino dele se revela no epílogo.
  - Sem 🚩`nome_nina`: ⚔️ **subchefe Bastião, o Oco**.
- **Andar da Comporta (revelação obrigatória do capítulo):** o herói *joga* a memória. Ele abre a comporta para sabotar o Farol, a névoa escapa e engole o destacamento de Heitor. Os gritos são os mesmos do Bosque.
  - Se 🚩`ouviu_heitor`: as palavras de Heitor se repetem na memória, com o peso que faltava.
  - Elara confessa que **sabia** e não contou: "Se eu tivesse contado, você teria vindo?" *(3ª pista.)*

### §2.4 Chefe: O Colecionador
No topo da escadaria, o Colecionador espera, sem pressa. Abre o manto: por dentro, centenas de frasquinhos, anéis, dentes, fitas. "Cada um, um pedaço de alguém. Você me deve uma peça, Arquiteto."
⚔️ **O Colecionador** (nunca morre).
- **Roubar** (intenção avisada: "os dedos dele se esticam para a sua mão"). Se o herói não **Defender** nesse turno e tiver o anel, o anel é roubado e se perde até o fim do jogo (🧩#1 perdido).
- Invoca Ecos Errantes.
- Com 50% de HP **foge** entre os frascos. Se 🚩`anel_vendido`, o anel cai no chão ao fugir: recuperado (🧩#1 de volta).

**Fim do capítulo:** diante da porta do núcleo, Elara pede o anel (ou, sem anel, uma gota do seu sangue na fechadura). A porta se abre e, na luz vermelha lá dentro, há uma figura com **o seu rosto**.
**[FIM DO CAPÍTULO 2]**

---

## §3 — CAPÍTULO 3: O Núcleo

### §3.1 A Câmara da Luz
"Não confie no que ela mostrar." A luz mostra três visões, uma de cada vez: (a) uma família que você nunca teve, chamando você para casa; (b) Elara entregando você ao Arconte; (c) você, velho, num mundo em paz.
- Cada visão tem um **detalhe errado** que só um fragmento específico revela (ex.: na visão (a) o anel está no dedo errado → 🧩#1).
- 🧩#9 Apontar a única memória **verdadeira** entre as falsas. Errar custa HP e uma luta contra a ilusão.

### §3.2 O Mar de Memórias *(revelação obrigatória do jogo)*
O núcleo é um oceano de névoa contida em vidro. **As Sombras são memórias**: a dor de milhares de pessoas, inclusive a sua.
- No fundo, o **primeiro frasco** traz o rótulo *"Solano — luto (Íris, 7 anos)"*. A primeira Sombra foi a dor do próprio Arconte.
- **Elara revela tudo:** Teo é seu irmão; ela quer as memórias dele de volta. Destruir o núcleo libera tudo de uma vez, e ela aceita o risco. "O mundo aguenta. O Teo não aguenta mais esperar."

### §3.3 O Eco
O que foi extraído de você vive aqui, com o seu rosto e a sua voz. Ele lembra de tudo e por isso defende **manter** o Farol: "Eu vi o que acontece quando se abre a comporta. Fui eu que abri."
- ⚔️ O Eco **usa as habilidades que o jogador aprendeu** (espelho do build).
- Com **≥ 6 fragmentos:** surge a opção **"Aceitar"**. Você reconhece cada memória que ele cita e o integra sem lutar. Só esse caminho destrava o Final 3.

### §3.4 Chefe final: Arconte Solano
Fundido ao núcleo por cabos de luz. Calmo até o fim. Lembra a resposta do jogador na ponte (§1.5).
⚔️ **Arconte Solano.**
- Regenera pelo núcleo a cada turno, a menos que o herói gaste turnos cortando os **condutores** (escolha de alvo).
- A luz alterna branca e vermelha: na **vermelha**, o Arconte fica mais forte e mais vulnerável a dano.
- Fala final, sem pedir perdão: "Eu só queria que ninguém precisasse lembrar da Íris como eu lembro."

### §3.5 A Escolha
Diante do núcleo exposto, com Elara ao lado:
- **Destruir** (Final 1): sinete ou sangue na fechadura central; Elara chora de alívio.
- **Manter** (Final 2): ocupar o lugar do Arconte nos cabos.
- **Devolver** (Final 3, só com ≥ 6 fragmentos e o Eco aceito): você lembra como a extração foi projetada e a inverte.

---

## §F — Finais e epílogos
Cada final tem uma sequência de epílogo curta (3 a 5 telas) e **um** pós-créditos.

| | Final 1 — Apagar a Luz | Final 2 — O Novo Vigilante | Final 3 — O Despertar |
|---|---|---|---|
| Mundo | A névoa se espalha; a dor volta violentamente; caos | Paz oca; o Farol segue aceso | Cada pessoa recebe de volta o que esqueceu; luto e cura ao mesmo tempo |
| Teo | Lembra tudo de uma vez e grita por dias | Continua cantando a mesma canção | Lembra; chora; reconhece Elara |
| Elara | Fica com Teo e cuida dele; não volta a falar com você | Vai embora sem olhar para trás | Fica e chama você pelo nome |
| Bastião | (se vivo) Defende a vila na névoa | (se vivo) Vira Esvaziado | (se vivo) Volta para Nina |
| Você | Livre, perseguido pela culpa | Preso aos cabos, para sempre | Lembra a comporta, os homens de Heitor e Teo. Carrega isso e segue |
| Pós-créditos | No horizonte, outros faróis acendem em **vermelho** | Uma cobaia acorda numa cela fria com um bilhete **na sua letra**: "Encontre o farol." | O Colecionador fecha a banca, guarda um objeto (o anel, se o roubou) e some na névoa |
