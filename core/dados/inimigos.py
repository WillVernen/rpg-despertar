"""Catálogo de inimigos. `criar_inimigo(id)` devolve uma instância nova a cada luta."""

from core.entidades import Inimigo

INIMIGOS = {
    "esqueleto": {
        "nome": "Esqueleto",
        "level": 1,
        "vida_maxima": 50,
        "ataque_base": 10,
        "defesa_base": 0,
        "xp_recompensa": 50,
        "msg_derrota": "Com um último golpe, a criatura se desfaz em uma pilha de ossos.",
    },
    "aberracao_lodo": {
        "nome": "Aberração do Lodo",
        "level": 2,
        "vida_maxima": 75,
        "ataque_base": 12,
        "defesa_base": 2,
        "xp_recompensa": 70,
        "msg_derrota": "A massa de ossos e lodo estremece e se desmancha em uma poça escura e fétida.",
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
    },
}


def criar_inimigo(inimigo_id):
    return Inimigo(**INIMIGOS[inimigo_id])
