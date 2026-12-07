"""
Catálogo de inimigos. `criar_inimigo(id)` devolve uma instância nova a cada luta.

Cada ação de inimigo:
    peso            chance relativa de ser sorteada
    multiplicador   sobre o ataque do inimigo (padrão 1.0)
    ignorar_defesa  opcional; o golpe atravessa a armadura
    intencao        texto mostrado no turno ANTERIOR ao golpe (o jogador pode reagir)
    golpe           completa "O(A) <inimigo> ..." quando a ação acontece
    status          opcional: {"id", "turnos", "chance"} aplicado no herói (Defender evita)
    roubar          opcional: lista de item_ids, em ordem de preferência; leva o primeiro
                    que o herói possuir (equipado ou no inventário). Defender evita.
                    Com multiplicador 0 a ação não causa dano.

`afinidades` multiplica o dano recebido por elemento ("fisico", "fogo", "sombra"):
> 1 é fraqueza, < 1 é resistência, ausente vale 1. "Analisar" revela.

Opcionais da luta (ver core/combate.py):
    eventos         [{"id", "texto", gatilho, "aviso"?, "efeito"?}] com gatilho
                    "a_cada": N (turnos N, 2N, ...), "turno": N (uma vez) ou
                    "vida_abaixo": fração (uma vez, vida do inimigo). `aviso` aparece
                    no turno anterior (só a_cada/turno). `efeito` em EFEITOS_EVENTO
                    ("expor": defesa do inimigo cai a 0 naquela rodada).
    modificadores   [{"flag", "nome", "bonus": {"ataque"|"defesa": n}, "texto"}]:
                    valem se a flag estiver em `heroi.progresso` ao começar a luta.
    foge_com        fração da vida (ex.: 0.5) em que o inimigo foge; a luta termina
                    em "inimigo_fugiu". `msg_fuga` narra a fuga.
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
}


def criar_inimigo(inimigo_id):
    return Inimigo(**INIMIGOS[inimigo_id])
