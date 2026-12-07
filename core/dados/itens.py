"""
Catálogo de itens. A chave é o ID estável (usado no inventário e no save).

Tipos: "cura" (consumível, `valor` = HP), "arma"/"armadura" (`bonus`),
"chave", "misterio", "material". `preco`/`preco_venda` em peças de cobre.
"""

ITENS = {
    "pocao_cura": {"nome": "Poção de Cura", "tipo": "cura", "valor": 50, "preco": 20},
    "anel_emblema_apagado": {
        "nome": "Anel com Emblema Apagado",
        "tipo": "misterio",
        "preco_venda": 200,
    },
    "olho_safira": {"nome": "Olho de Safira", "tipo": "chave"},
    "dente_lobo": {"nome": "Dente de Lobo", "tipo": "material"},
    "viga_madeira": {"nome": "Viga de Madeira", "tipo": "arma", "bonus": 10},
    "espada_curta_ferro": {"nome": "Espada Curta de Ferro", "tipo": "arma", "bonus": 15},
    "broquel_madeira": {
        "nome": "Broquel de Madeira",
        "tipo": "armadura",
        "bonus": 2,
        "preco": 40,
    },
}


def nome(item_id):
    return ITENS[item_id]["nome"]


def descricao(item_id):
    item = ITENS[item_id]
    if item["tipo"] == "cura":
        return f"Cura {item['valor']} HP"
    return "Diversos"


def id_por_nome(nome_item):
    """Acha o ID pelo nome de exibição (para migrar saves antigos). None se não existir."""
    for item_id, item in ITENS.items():
        if item["nome"] == nome_item:
            return item_id
    return None
