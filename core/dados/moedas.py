"""Dinheiro é guardado como um inteiro em peças de cobre (PC); só a exibição usa PO/PP/PC."""

PC = 1
PP = 10
PO = 100


def formatar(cobre):
    """Ex.: 215 -> '2 PO, 1 PP, 5 PC'; 0 -> '0 PC'."""
    po, resto = divmod(cobre, PO)
    pp, pc = divmod(resto, PP)
    partes = [f"{qtd} {sigla}" for qtd, sigla in ((po, "PO"), (pp, "PP"), (pc, "PC")) if qtd]
    return ", ".join(partes) or "0 PC"
