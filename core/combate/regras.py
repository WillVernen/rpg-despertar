"""Regras puras do combate (sem I/O; usadas pelo jogo e por tools/simular.py). Aceitam `rng`."""

import random

from core.dados import itens
from core.dados.inimigos import ACAO_PADRAO

VARIACAO_DANO = 0.15  # ±15% em todo golpe
MULT_CRITICO = 1.5
REDUCAO_DEFENDER = 0.5  # Defender corta metade do próximo golpe inimigo
MANA_DEFENDER = 0.10  # e recupera 10% da mana máxima
SANGRAMENTO_FRACAO = 0.05  # dano por rodada: 5% da vida máxima, ignora defesa

ELEMENTOS = {"fisico": "físico", "fogo": "fogo", "sombra": "sombra"}
ATRIBUTOS = {
    "ataque": lambda p: p.calcular_ataque(),
    "poder": lambda p: p.calcular_poder(),
}


def rolar_dano(valor, chance_critico=0.0, rng=random):
    """Aplica a variação de ±15% e testa o crítico. Devolve (dano, critico)."""
    dano = valor * rng.uniform(1 - VARIACAO_DANO, 1 + VARIACAO_DANO)
    critico = rng.random() < chance_critico
    if critico:
        dano *= MULT_CRITICO
    return max(1, round(dano)), critico


def afinidade(alvo, elemento):
    """Multiplicador do alvo contra o elemento: > 1 fraqueza, < 1 resistência."""
    return getattr(alvo, "afinidades", {}).get(elemento, 1.0)


def fraquezas_e_resistencias(alvo):
    """Devolve ([fraquezas], [resistências]) com os nomes dos elementos."""
    fraquezas = [ELEMENTOS[e] for e in ELEMENTOS if afinidade(alvo, e) > 1]
    resistencias = [ELEMENTOS[e] for e in ELEMENTOS if afinidade(alvo, e) < 1]
    return fraquezas, resistencias


def golpear(
    atacante, alvo, valor=None, ignorar_defesa=False, reducao=0.0, elemento="fisico", rng=random
):
    """Rola o dano de `atacante` (ou de `valor`) e aplica em `alvo`. Devolve (dano_causado, critico)."""
    if valor is None:
        valor = atacante.calcular_ataque()
    dano, critico = rolar_dano(valor * afinidade(alvo, elemento), atacante.chance_critico, rng)
    if reducao:
        dano = max(1, round(dano * (1 - reducao)))
    return alvo.receber_dano(dano, ignorar_defesa=ignorar_defesa), critico


def valor_habilidade(heroi, habilidade):
    """Dano ou cura base da habilidade: atributo × multiplicador."""
    atributo = ATRIBUTOS[habilidade["atributo"]](heroi)
    return max(1, round(atributo * habilidade.get("multiplicador", 1.0)))


def usar_habilidade(heroi, alvo, habilidade, rng=random):
    """Aplica a habilidade (a mana já deve ter sido paga).

    Devolve {"dano", "critico", "cura", "status"} — status é o id aplicado no alvo, ou None.
    """
    valor = valor_habilidade(heroi, habilidade)
    if habilidade["tipo"] == "cura":
        if habilidade.get("purificar"):
            heroi.status.clear()
        return {"dano": 0, "critico": False, "cura": heroi.curar(valor), "status": None}
    dano, critico = golpear(
        heroi,
        alvo,
        valor,
        ignorar_defesa=habilidade.get("ignorar_defesa", False),
        elemento=habilidade.get("elemento", "fisico"),
        rng=rng,
    )
    status = None
    if alvo.esta_vivo() and aplicar_status(alvo, habilidade.get("status"), rng):
        status = habilidade["status"]["id"]
    return {"dano": dano, "critico": critico, "cura": 0, "status": status}


# --- status (sangramento, atordoado) ---


def aplicar_status(alvo, efeito, rng=random):
    """Testa a chance e aplica o efeito {"id", "turnos", "chance"}. Não acumula: renova a duração."""
    if not efeito:
        return False
    if efeito.get("chance", 1.0) < 1 and rng.random() >= efeito["chance"]:
        return False
    alvo.status[efeito["id"]] = max(alvo.status.get(efeito["id"], 0), efeito["turnos"])
    return True


def _consumir_status(personagem, status_id):
    personagem.status[status_id] -= 1
    if personagem.status[status_id] <= 0:
        del personagem.status[status_id]


def perde_a_vez(personagem):
    """Se estiver atordoado, consome o atordoamento e devolve True."""
    if personagem.status.get("atordoado"):
        _consumir_status(personagem, "atordoado")
        return True
    return False


def sangrar(personagem):
    """Dano de sangramento do fim da rodada. Devolve o dano (0 se não sangra)."""
    if not personagem.status.get("sangramento") or not personagem.esta_vivo():
        return 0
    _consumir_status(personagem, "sangramento")
    dano = max(1, round(personagem.vida_maxima * SANGRAMENTO_FRACAO))
    return personagem.receber_dano(dano, ignorar_defesa=True)


def defender(heroi):
    """Recupera parte da mana. A redução de dano é aplicada no golpe inimigo seguinte."""
    recuperada = min(int(heroi.mana_maxima * MANA_DEFENDER), heroi.mana_maxima - heroi.mana)
    heroi.mana += recuperada
    return recuperada


def acoes_do_inimigo(inimigo):
    return getattr(inimigo, "acoes", None) or [ACAO_PADRAO]


def escolher_acao_inimigo(inimigo, rng=random):
    """Sorteia a próxima ação do inimigo pelos pesos."""
    acoes = acoes_do_inimigo(inimigo)
    sorteio = rng.random() * sum(acao["peso"] for acao in acoes)
    for acao in acoes:
        sorteio -= acao["peso"]
        if sorteio < 0:
            return acao
    return acoes[-1]


def executar_acao_inimigo(inimigo, heroi, acao, reducao=0.0, rng=random):
    """Aplica a ação sorteada no herói. Devolve (dano_causado, critico). Multiplicador 0: sem golpe."""
    multiplicador = acao.get("multiplicador", 1.0)
    if multiplicador <= 0:
        return 0, False
    valor = inimigo.calcular_ataque() * multiplicador
    return golpear(
        inimigo,
        heroi,
        valor,
        ignorar_defesa=acao.get("ignorar_defesa", False),
        reducao=reducao,
        elemento=acao.get("elemento", "fisico"),
        rng=rng,
    )


def resolver_turno_inimigo(inimigo, heroi, acao, defendendo=False, rng=random):
    """Vez do inimigo: perde a vez se atordoado; senão golpeia, tenta aplicar o status da ação
    e tenta roubar (a guarda de quem defende impede o status e o roubo).

    Devolve {"atordoado", "dano", "critico", "status", "status_bloqueado", "roubado",
    "roubo_bloqueado"}.
    """
    resultado = {
        "atordoado": False,
        "dano": 0,
        "critico": False,
        "status": None,
        "status_bloqueado": False,
        "roubado": None,
        "roubo_bloqueado": False,
    }
    if perde_a_vez(inimigo):
        resultado["atordoado"] = True
        return resultado
    reducao = REDUCAO_DEFENDER if defendendo else 0.0
    resultado["dano"], resultado["critico"] = executar_acao_inimigo(
        inimigo, heroi, acao, reducao=reducao, rng=rng
    )
    efeito = acao.get("status")
    if efeito and heroi.esta_vivo():
        if defendendo:
            resultado["status_bloqueado"] = True
        elif aplicar_status(heroi, efeito, rng):
            resultado["status"] = efeito["id"]
    if acao.get("roubar") and heroi.esta_vivo():
        if defendendo:
            resultado["roubo_bloqueado"] = True
        else:
            resultado["roubado"] = roubar(inimigo, heroi, acao["roubar"])
    return resultado


def roubar(inimigo, heroi, alvos):
    """Leva o primeiro item de `alvos` que o herói possuir. Devolve o item_id ou None."""
    for item_id in alvos:
        if heroi.possui(item_id) and heroi.perder_item(item_id):
            inimigo.itens_roubados.append(item_id)
            return item_id
    return None


def usar_item_de_dano(heroi, alvo, item_id, rng=random):
    """Consome o item (tipo "dano") e o arremessa no alvo. Devolve (dano_causado, critico)."""
    item = itens.ITENS[item_id]
    heroi.remover_item(item_id)
    return golpear(
        heroi,
        alvo,
        item["valor"],
        ignorar_defesa=item.get("ignorar_defesa", False),
        elemento=item.get("elemento", "fisico"),
        rng=rng,
    )
