from core.save import salvar_jogo
from core.cenas.masmorra import (
    cena_bifurcacao,
    cena_porta_madeira,
    cena_escadaria,
    cena_salao_alagado,
    cena_enigma_porta,
)
from core.cenas.floresta import (
    cena_superficie,
    cena_floresta_inicio,
    cena_acampamento,
    cena_trilha_lobos,
)
from core.cenas.cabana import cena_cabana
from core.cenas.bosque import cena_bosque, cena_fogueira_elara
from core.cenas.ponte import cena_ponte, cena_fim_capitulo_1

CENAS = {
    "bifurcacao": cena_bifurcacao,
    "porta_madeira": cena_porta_madeira,
    "escadaria": cena_escadaria,
    "salao_alagado": cena_salao_alagado,
    "enigma_porta": cena_enigma_porta,
    "superficie": cena_superficie,
    "floresta_inicio": cena_floresta_inicio,
    "acampamento": cena_acampamento,
    "trilha_lobos": cena_trilha_lobos,
    "cabana": cena_cabana,
    "bosque": cena_bosque,
    "fogueira_elara": cena_fogueira_elara,
    "ponte": cena_ponte,
    "fim_capitulo_1": cena_fim_capitulo_1,
}

CHECKPOINTS = set(CENAS)

FINAIS = {"derrota", "fim_de_jogo"}


def iniciar_exploracao(heroi, sala_inicial="bifurcacao"):
    sala_atual = sala_inicial
    ultimo_checkpoint = None

    while heroi.esta_vivo() and sala_atual not in FINAIS:
        cena = CENAS.get(sala_atual)
        if cena is None:
            print(f"\n[Erro] Sala desconhecida: '{sala_atual}'. Voltando ao menu.")
            input("\n(Pressione ENTER para continuar)")
            return "erro"

        if sala_atual != ultimo_checkpoint and sala_atual in CHECKPOINTS:
            salvar_jogo(heroi, sala_atual)
            ultimo_checkpoint = sala_atual

        sala_atual = cena(heroi)

    if not heroi.esta_vivo():
        return "derrota"
    return sala_atual
