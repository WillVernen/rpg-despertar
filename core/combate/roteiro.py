"""Regras das lutas do roteiro: modificadores por flag, eventos por turno e fuga do inimigo.

Os campos ficam em `core/dados/inimigos.py` (ver a docstring de lá).
"""

from core.combate.regras import sangrar

EFEITOS_EVENTO = {"expor": lambda inimigo: setattr(inimigo, "exposto", True)}


def aplicar_modificadores(inimigo, progresso):
    """Ativa os modificadores do inimigo cujas flags estão no progresso. Devolve os ativados."""
    inimigo.bonus, inimigo.ativos = {}, []
    ativados = [m for m in inimigo.modificadores if (progresso or {}).get(m["flag"])]
    for mod in ativados:
        for atributo, valor in mod.get("bonus", {}).items():
            inimigo.bonus[atributo] = inimigo.bonus.get(atributo, 0) + valor
        inimigo.ativos.append(mod["nome"])
    return ativados


def _dispara(evento, turno, inimigo):
    if "a_cada" in evento:
        return turno % evento["a_cada"] == 0
    if evento["id"] in inimigo.eventos_disparados:
        return False
    if "turno" in evento:
        return turno == evento["turno"]
    if "vida_abaixo" in evento:
        return inimigo.vida <= inimigo.vida_maxima * evento["vida_abaixo"]
    return False


def iniciar_turno(inimigo, turno):
    """Dispara os eventos do turno e aplica os efeitos deles. Devolve os eventos disparados."""
    disparados = [e for e in inimigo.eventos if _dispara(e, turno, inimigo)]
    for evento in disparados:
        inimigo.eventos_disparados.add(evento["id"])
        if evento.get("efeito"):
            EFEITOS_EVENTO[evento["efeito"]](inimigo)
    return disparados


def avisos_do_turno(inimigo, turno):
    """Avisos dos eventos marcados (a_cada/turno) que disparam no turno seguinte."""
    return [
        e["aviso"]
        for e in inimigo.eventos
        if e.get("aviso") and "vida_abaixo" not in e and _dispara(e, turno + 1, inimigo)
    ]


def encerrar_rodada(heroi, inimigo):
    """Sangramentos do fim da rodada e fim dos efeitos de evento. Devolve (dano_heroi, dano_inimigo)."""
    inimigo.exposto = False
    return sangrar(heroi), sangrar(inimigo)


def inimigo_foge(inimigo):
    """O inimigo com `foge_com` foge ao chegar nessa fração da vida (mesmo que ela zere)."""
    return inimigo.foge_com is not None and inimigo.vida <= inimigo.vida_maxima * inimigo.foge_com
