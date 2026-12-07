"""
Catálogo de inimigos. `criar_inimigo(id)` devolve uma instância nova a cada luta.

Cada ação de inimigo:
    peso            chance relativa de ser sorteada
    multiplicador   sobre o ataque do inimigo (padrão 1.0)
    ignorar_defesa  opcional; o golpe atravessa a armadura
    intencao        texto mostrado no turno ANTERIOR ao golpe (o jogador pode reagir)
    golpe           completa "<O inimigo> ..." quando a ação acontece
    status          opcional: {"id", "turnos", "chance"} aplicado no herói (Defender evita)
    roubar          opcional: lista de item_ids, em ordem de preferência; leva o primeiro
                    que o herói possuir (equipado ou no inventário). Defender evita.
                    Com multiplicador 0 a ação não causa dano.

`afinidades` multiplica o dano recebido por elemento ("fisico", "fogo", "sombra"):
> 1 é fraqueza, < 1 é resistência, ausente vale 1. "Analisar" revela.

Opcionais da luta (ver core/combate/roteiro.py):
    eventos         [{"id", "texto", gatilho, "aviso"?, "efeito"?}] com gatilho
                    "a_cada": N (turnos N, 2N, ...), "turno": N (uma vez) ou
                    "vida_abaixo": fração (uma vez, vida do inimigo). `aviso` aparece
                    no turno anterior (só a_cada/turno). `efeito` em EFEITOS_EVENTO
                    ("expor": defesa do inimigo cai a 0 naquela rodada).
    modificadores   [{"flag", "nome", "bonus": {"ataque"|"defesa": n}, "texto"}]:
                    valem se a flag estiver em `heroi.progresso` ao começar a luta.
    foge_com        fração da vida (ex.: 0.5) em que o inimigo foge; a luta termina
                    em "inimigo_fugiu". `msg_fuga` narra a fuga.

Texto: `genero` ("masculino" padrão; "feminino" faz "a Aberração", "atordoada"),
`nome_proprio` (pessoa: sem artigo, "Heitor ataca") e `msg_entrada` (abre a luta
no lugar de "<Um inimigo> surge das sombras...").
"""

from core.entidades import Inimigo

ACAO_PADRAO = {
    "id": "ataque",
    "peso": 1,
    "multiplicador": 1.0,
    "intencao": "A criatura te encara, pronta para atacar.",
    "golpe": "avança e te atinge",
}

INIMIGOS = {
    "esqueleto": {
        "nome": "Esqueleto",
        "level": 1,
        "vida_maxima": 50,
        "ataque_base": 10,
        "defesa_base": 0,
        "xp_recompensa": 50,
        "msg_derrota": "Com um último golpe, a criatura se desfaz em uma pilha de ossos.",
        "afinidades": {"fogo": 0.5, "sombra": 0.5},
        "acoes": [
            {
                "id": "pancada",
                "peso": 4,
                "multiplicador": 0.75,
                "intencao": "A criatura ergue os braços ossudos e cambaleia na sua direção.",
                "golpe": "golpeia você com os punhos ossudos",
            },
            {
                "id": "investida",
                "peso": 1,
                "multiplicador": 2.2,
                "intencao": "Ossos estalam: a criatura se encolhe e firma os pés, preparando uma investida pesada...",
                "golpe": "se lança contra você com todo o peso do corpo",
                "status": {"id": "atordoado", "turnos": 1, "chance": 0.5},
            },
        ],
    },
    "aberracao_lodo": {
        "nome": "Aberração do Lodo",
        "genero": "feminino",
        "level": 2,
        "vida_maxima": 75,
        "ataque_base": 12,
        "defesa_base": 2,
        "xp_recompensa": 70,
        "msg_derrota": "A massa de ossos e lodo estremece e se desmancha em uma poça escura e fétida.",
        "afinidades": {"fisico": 0.75, "fogo": 1.5},
        "acoes": [
            {
                "id": "chicote",
                "peso": 4,
                "multiplicador": 0.8,
                "intencao": "A massa de lodo se contorce, estendendo tentáculos viscosos.",
                "golpe": "chicoteia você com um tentáculo de lodo",
            },
            {
                "id": "jato_acido",
                "peso": 1,
                "multiplicador": 1.8,
                "ignorar_defesa": True,
                "intencao": "A criatura incha e borbulha; algo corrosivo sobe por dentro dela...",
                "golpe": "vomita um jato de lodo ácido que atravessa sua proteção",
            },
        ],
    },
    "lobo_corrompido": {
        "nome": "Lobo Corrompido",
        "level": 2,
        "vida_maxima": 55,
        "ataque_base": 14,
        "defesa_base": 1,
        "xp_recompensa": 40,
        "msg_derrota": "A fera solta um último ganido rouco e desaba sobre as folhas secas.",
        "nome_conhecido": True,
        "afinidades": {"fogo": 1.5, "sombra": 0.5},
        "acoes": [
            {
                "id": "mordida",
                "peso": 4,
                "multiplicador": 0.75,
                "intencao": "O lobo rosna baixo e circula você, procurando uma abertura.",
                "golpe": "avança e crava os dentes em você",
            },
            {
                "id": "salto",
                "peso": 1,
                "multiplicador": 2.2,
                "intencao": "O lobo se agacha, os músculos tensos, pronto para saltar...",
                "golpe": "salta sobre você com as garras à frente",
                "status": {"id": "sangramento", "turnos": 3, "chance": 1.0},
            },
        ],
    },
    "espectro_nevoa": {
        "nome": "Espectro da Névoa",
        "level": 3,
        "vida_maxima": 90,
        "ataque_base": 15,
        "defesa_base": 10,
        "xp_recompensa": 150,
        "msg_derrota": "A figura se desfaz em fiapos de névoa. Por um instante, você ouve alguém rir baixinho.",
        "afinidades": {"fogo": 1.5, "sombra": 1.5},
        "acoes": [
            {
                "id": "toque_frio",
                "peso": 4,
                "multiplicador": 0.8,
                "intencao": "A névoa se adensa em braços longos que tateiam o ar à sua volta.",
                "golpe": "atravessa você com um toque gelado",
            },
            {
                "id": "lembranca_alheia",
                "peso": 1,
                "multiplicador": 1.5,
                "ignorar_defesa": True,
                "intencao": "O rosto do espectro muda; ele sussurra algo que não é seu...",
                "golpe": "despeja na sua mente a memória de um estranho",
                "status": {"id": "atordoado", "turnos": 1, "chance": 0.5},
            },
        ],
    },
    "cacador_corrompido": {
        "nome": "Caçador Corrompido",
        "level": 3,
        "vida_maxima": 85,
        "ataque_base": 17,
        "defesa_base": 3,
        "xp_recompensa": 110,
        "msg_derrota": "O caçador tomba de joelhos. A insígnia do Santuário ainda brilha no ombro dele.",
        "afinidades": {"fogo": 1.25, "sombra": 0.5},
        "acoes": [
            {
                "id": "estocada",
                "peso": 3,
                "multiplicador": 0.8,
                "intencao": "O caçador gira a faca entre os dedos e muda de posição, leve.",
                "golpe": "dá uma estocada rápida",
            },
            {
                "id": "talho",
                "peso": 2,
                "multiplicador": 1.1,
                "intencao": "O caçador abaixa o corpo e mira as suas pernas...",
                "golpe": "abre um talho fundo na sua coxa",
                "status": {"id": "sangramento", "turnos": 2, "chance": 1.0},
            },
        ],
    },
    "bastiao_oco": {
        "nome": "Bastião, o Oco",
        "level": 4,
        "vida_maxima": 180,
        "ataque_base": 21,
        "defesa_base": 4,
        "xp_recompensa": 180,
        "msg_derrota": "Bastião desaba. Antes de virar cinza, os olhos dele clareiam por um segundo.",
        "nome_conhecido": True,
        "nome_proprio": True,
        "msg_entrada": "Bastião, o Oco, avança sem olhar onde pisa. Não há mais ninguém ali dentro.",
        "afinidades": {"fogo": 1.25, "sombra": 0.5},
        "acoes": [
            {
                "id": "garra",
                "peso": 4,
                "multiplicador": 0.9,
                "intencao": "Bastião arrasta os pés na sua direção, a mão negra aberta.",
                "golpe": "rasga você com dedos que já não são dedos",
            },
            {
                "id": "golpe_de_guarda",
                "peso": 1,
                "multiplicador": 2.0,
                "intencao": "Por hábito, o corpo dele assume a postura de um guarda: pés firmes, ombro baixo...",
                "golpe": "acerta você com uma ombrada de soldado",
                "status": {"id": "atordoado", "turnos": 1, "chance": 0.5},
            },
        ],
        "eventos": [
            {
                "id": "nina",
                "vida_abaixo": 0.5,
                "texto": "Bastião para por um instante. \"Nina...?\" Depois a sombra volta aos olhos dele.",
            },
        ],
    },
    "heitor": {
        "nome": "Heitor Cinzalume",
        "level": 4,
        "vida_maxima": 240,
        "ataque_base": 20,
        "defesa_base": 8,
        "xp_recompensa": 300,
        "msg_derrota": "Heitor cai de joelhos. A lanterna rola pela ponte e o fogo negro se apaga.",
        "nome_conhecido": True,
        "nome_proprio": True,
        "msg_entrada": "Heitor ergue a alabarda. Dentro da lanterna, o fogo fica negro.",
        "afinidades": {"sombra": 0.5},
        "acoes": [
            {
                "id": "alabarda",
                "peso": 4,
                "multiplicador": 0.85,
                "intencao": "Heitor gira a alabarda e avança um passo, a lâmina baixa.",
                "golpe": "corta você com a alabarda",
            },
            {
                "id": "fogo_negro",
                "peso": 1,
                "multiplicador": 1.4,
                "ignorar_defesa": True,
                "intencao": "Heitor ergue a lanterna; a chama dentro dela fica preta...",
                "golpe": "lança em você uma labareda de fogo negro",
            },
            {
                "id": "investida",
                "peso": 1,
                "multiplicador": 2.0,
                "intencao": "Heitor finca o pé na pedra e recua a alabarda para um golpe com o corpo todo...",
                "golpe": "investe com a alabarda e te joga contra o parapeito",
                "status": {"id": "atordoado", "turnos": 1, "chance": 0.5},
            },
        ],
        "eventos": [
            {
                "id": "luz_do_farol",
                "a_cada": 3,
                "aviso": "O feixe do Farol começa a varrer a ponte na sua direção...",
                "texto": "A luz do Farol cruza a ponte e cega Heitor: a guarda dele se abre!",
                "efeito": "expor",
            },
            {
                "id": "voce_desenhou",
                "vida_abaixo": 0.5,
                "texto": "\"Você desenhou esta ponte. Lembra? Claro que não.\"",
            },
        ],
        "modificadores": [
            {
                "flag": "sombras_alertadas",
                "nome": "Em Guarda",
                "bonus": {"ataque": 4},
                "texto": "Ele estava esperando por você.",
            },
        ],
    },
}


def criar_inimigo(inimigo_id):
    return Inimigo(**INIMIGOS[inimigo_id])
