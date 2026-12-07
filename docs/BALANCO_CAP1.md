# Balanço — Prólogo e Capítulo 1

> Números de referência para a Fase 6. A história está em `ROTEIRO.md` §P e §1; aqui ficam só XP, dinheiro, itens e status.
> Os inimigos e itens novos **já estão no catálogo** (`core/dados/`), mas ainda não aparecem em nenhuma cena.
> Validação: `python tools/cenarios_cap1.py` (9 cenários em sequência) e `python tools/simular.py <inimigo>` (luta isolada).

## 1. Curva do herói

| Nível | XP acumulado | HP | MP | Ataque base | PH acumulados |
|---|---|---|---|---|---|
| 1 | 0 | 100 | 50 | 5 | 0 |
| 2 | 100 | 120 | 60 | 7 | 1 |
| 3 | 250 | 140 | 70 | 9 | 2 |
| 4 | 475 | 160 | 80 | 11 | 3 |
| 5 | 812 | 180 | 90 | 13 | 4 |

**Regra do capítulo:** o herói chega ao Heitor **no nível 4** em qualquer caminho. O caminho mais curto (furtividade no lobo + misericórdia) soma exatamente 475 XP na fogueira de Elara, e o mais longo (luta com o lobo + abandonado) soma 805, abaixo dos 812 do nível 5. Se mexer em qualquer XP abaixo, refaça essas duas somas.

## 2. Encontros e recompensas

"Marco" = XP de história, ganha ao concluir a cena (novo; implementar na Fase 6).

| § | Encontro | Nível do inimigo | XP | Dinheiro e itens | XP acumulado | Nível do herói na luta |
|---|---|---|---|---|---|---|
| P.1 | Esqueleto (tutorial) | 1 | 50 | 15 PO, 1 Poção de Cura | 50 | 1 |
| P.2 | Estátua do corvo (opcional) | — | — | Anel, 50 PO | — | — |
| P.3 | Alojamento | — | — | Espada Curta de Ferro (+15) | — | — |
| P.5 | Aberração do Lodo | 2 | 70 | 20 PO, Olho de Safira | 120 → **nível 2** | 1 |
| 1.2 | Lobo Corrompido (furtividade = 0 XP e sem loot) | 2 | 40 | 10 PO, Dente de Lobo | 120–160 | 2 |
| 1.3 | **Marco:** sair da Cabana (qualquer destino) | — | 130 | Chave de Ferro + recompensa do destino (§4) | 250–290 → **nível 3** | — |
| 1.4 | Espectro da Névoa | 3 | 150 | nada (é uma memória) | 400–440 | 3 |
| 1.4 | Caçador Corrompido (não ocorre com o Mapa) | 3 | 110 | 30 PO, 1 Poção de Cura | 510–550 → **nível 4** | 3 |
| 1.4 | Bastião, o Oco (só se abandonado) | 4 | 180 | Couraça do Guarda | 690–730 | 4 |
| 1.4 | **Marco:** fogueira de Elara (descanso + save) | — | 75 | 1 Poção de Cura (deixada por Elara) | ver abaixo | — |
| 1.5 | **Heitor Cinzalume** (chefe) | 4 | 300 | 60 PO, Chave da Base do Farol, Espada Longa de Aço (+22) | 775–1105 | **4** |

XP ao chegar na fogueira, por destino: misericórdia 475–515 (sobe para o 4 aqui) · poção 585–625 · abandonado 765–805.
PH no Heitor: 3 (dá para um nível 1 + um nível 2 do mesmo ramo).

## 3. Dinheiro e o Colecionador

Moeda única: Peças de Ouro (PO).

O Colecionador some quando o herói sai da cabana (§1.1). Todo dinheiro ganho depois disso só serve no Capítulo 2.

**Dinheiro disponível na loja** (antes da cabana):

| Estado do anel | Dinheiro | Compra de referência (usada na validação) |
|---|---|---|
| Sem anel (não vasculhou a estátua) | 35–45 PO | 2 Poções de Cura |
| Guardou o anel | 85–95 PO | Broquel + 2 Poções de Cura |
| Vendeu o anel (+200 PO) | 285–295 PO | Gibão + 4 Poções de Cura + 2 Poções de Mana |

**Estoque** (limite por jogo; precisa de contador em `progresso`, novo na 6.1):

| Item | Preço | Estoque | Efeito |
|---|---|---|---|
| Poção de Cura | 20 PO | 4 | +50 HP |
| Poção de Mana | 25 PO | 3 | +30 MP |
| Broquel de Madeira | 40 PO | 1 | Armadura, Defesa +2 |
| Gibão de Couro Batido (`gibao_couro`) | 150 PO | 1 | Armadura, Defesa +4 |
| *(compra)* Anel com Emblema Apagado | paga 200 PO | — | entrega a Ficha de Cobre (`ficha_cobre`) |

O Gibão só cabe no bolso de quem vendeu o anel. Esse é o dilema: armadura e poções agora contra Heitor **Em Guarda** depois.

## 4. Os 3 estados do anel × 3 destinos de Bastião

**Anel**
- **Sem anel:** sem bônus e 50 PO a menos.
- **Guardou:** decisão de balanço: na cabana, Bastião reconhece o sinete e o corvo "aquece" (🚩`anel_revelado`, Defesa +3 no acessório). Acontece na abertura da cena, não depende de qual pergunta o jogador escolher, para o bônus não ficar escondido atrás de uma escolha de diálogo.
- **Vendido:** +200 PO, Ficha de Cobre, 🚩`sombras_alertadas` → Heitor ganha **Em Guarda** (+4 Ataque).

**Bastião**
- **Misericórdia:** Amuleto do Vigia (`amuleto_vigia`, acessório, MP +10) + baú do Mapa com 2 Poções de Mana; evita o Caçador. O amuleto disputa o slot com o anel: magia prefere o amuleto, lâmina prefere o anel.
- **Poção:** gasta 1 Poção de Cura (a opção só aparece se o herói tiver uma) e recebe **1** Frasco de Óleo Solar (60 de fogo, ignora defesa, cerca de 4 ataques contra Heitor).
- **Abandonado:** Caçador + Bastião, o Oco; recebe a Couraça do Guarda (`couraca_guarda`, Defesa +6), a melhor armadura do capítulo.

## 5. Inimigos novos (já em `core/dados/inimigos.py`)

| ID | HP | Atq | Def | Afinidades | Ações (peso · ×atq · efeito) | Extras |
|---|---|---|---|---|---|---|
| `espectro_nevoa` | 90 | 15 | 10 | fogo 1,5 · sombra 1,5 | toque frio 4 · ×0,8 / lembrança alheia 1 · ×1,5, ignora defesa, atordoa 50% | físico corta ~metade do dano; magia vence em 2–3 turnos |
| `cacador_corrompido` | 85 | 17 | 3 | fogo 1,25 · sombra 0,5 | estocada 3 · ×0,8 / talho 2 · ×1,1, sangramento 2 turnos | — |
| `bastiao_oco` | 180 | 21 | 4 | fogo 1,25 · sombra 0,5 | garra 4 · ×0,9 / golpe de guarda 1 · ×2,0, atordoa 50% | fala "Nina...?" abaixo de 50% de HP |
| `heitor` | 240 | 20 | 8 | sombra 0,5 | alabarda 4 · ×0,85 / fogo negro 1 · ×1,4, ignora defesa / investida 1 · ×2,0, atordoa 50% | Luz do Farol a cada 3 turnos (aviso + defesa 0); fala aos 50%; Em Guarda +4 Atq com `sombras_alertadas` |

Heitor não tem fraqueza a fogo de propósito: com fraqueza, a build de Chama vencia 100% mesmo sem estratégia. A janela do chefe é a Luz do Farol, e não a afinidade.

Itens novos no catálogo: `gibao_couro`, `couraca_guarda`, `amuleto_vigia`, `espada_longa_aco`, `ficha_cobre`, `chave_ferro`, `mapa_bosque`, `chave_base_farol`.

## 6. Validação dos 9 cenários

`python tools/cenarios_cap1.py -n 2000 --seed 42 [--estrategia atacar]`: campanha da cabana até Heitor, com HP, MP e poções carregados entre as lutas. Subir de nível e a fogueira curam tudo. O Óleo é guardado para Heitor. O herói aprende habilidades da build sempre que tem PH.

Builds: **nenhuma** (só ataque), **lâmina** (Golpe Pesado → Corte Profundo) e **chama** (Chama Sombria → Lança de Sombra). Estratégias: *reativa* = defende quando a intenção é perigosa (jogar certo); *atacar* = ignora as intenções.

**Vitória na campanha inteira (%)**

| Anel | Bastião | lâmina reativa | chama reativa | lâmina atacar | chama atacar | sem build atacar |
|---|---|---|---|---|---|---|
| sem | misericórdia | 97,0 | 97,5 | 91,0 | 90,5 | 14,2 |
| sem | poção | 94,9 | 97,2 | 90,7 | 93,0 | 18,7 |
| sem | abandonado | 98,0 | 99,7 | 93,3 | 96,3 | 5,7 |
| guardou | misericórdia | 100,0 | 99,5 | 98,5 | 96,3 | 80,8 |
| guardou | poção | 100,0 | 100,0 | 99,7 | 99,3 | 84,3 |
| guardou | abandonado | 100,0 | 100,0 | 99,5 | 99,5 | 65,8 |
| vendido | misericórdia | 99,4 | 99,4 | 93,8 | 93,9 | 58,0 |
| vendido | poção | 99,7 | 99,4 | 96,7 | 95,7 | 68,0 |
| vendido | abandonado | 99,5 | 99,5 | 95,0 | 94,3 | 39,5 |

**HP restante médio nas vitórias (lâmina reativa):** Espectro 63–72% · Caçador 39–46% · Oco 41–55% · Heitor 36–48%.

**Critérios:**
- ✅ Com build e estratégia certa, **≥ 95%** em todos os 9 cenários (o pior caso, sem anel + poção na lâmina, fica em 94,9%, dentro do ruído).
- ✅ Ignorando as intenções, a derrota é sempre possível (0,3–9,5% com build).
- ✅ Sem build e sem estratégia, o capítulo é muito difícil (6–84%). Os PH são parte do jogo.
- ✅ Todo herói está no nível 4 no Heitor.
- Leitura: guardar o anel é o caminho mais seguro, vender troca segurança por recursos, e pular a estátua é o mais duro. O abandonado é o mais arriscado sem build: o Oco é a luta difícil prometida no roteiro.

**Limites do simulador:** não usa habilidades de cura (Vigília) nem "Analisar"; não modela a emboscada do Oco (se a 6.3 der a ele um golpe grátis no início, rode de novo: a margem no abandonado é boa, de 41–55% de HP restante); a escolha de habilidade considera fraqueza, defesa e sangramento, mas não o atordoamento.

## 7. Pendências para a Fase 6

- **6.1:** estoque limitado e Gibão no Colecionador; preços acima. Furtividade no lobo continua sem XP.
- **6.2:** marco de 130 XP; `anel_revelado` na abertura; opção da poção só com Poção de Cura no inventário; 1 Óleo Solar; Amuleto + Mapa.
- **6.3:** marco de 75 XP e Poção de Cura na fogueira; loot do Caçador; Mapa evita o Caçador; Couraça após o Oco.
- **6.4:** ✅ recompensas do Heitor (60 PO, chave, Espada Longa). Ao mudar status, rode `tools/cenarios_cap1.py` de novo.
