"""Dinheiro: um inteiro em Peças de Ouro (PO), a única moeda do jogo."""

SIGLA = "PO"


def formatar(valor):
    """Ex.: 215 -> '215 PO'."""
    return f"{valor} {SIGLA}"
