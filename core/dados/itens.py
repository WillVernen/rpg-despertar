"""
Catálogo de itens. A chave é o ID estável (usado no inventário e no save).

Tipos:
    "cura" / "mana"   consumíveis: `valor` = HP / MP recuperados
    "dano"            consumível só de combate: `valor` = dano base (rola variação e
                      crítico), `elemento` (padrão "fisico"), `ignorar_defesa` opcional
    "equipamento"     vai num slot (`slot` em SLOTS); `bonus` = {atributo: valor}
                      com atributo em ATRIBUTOS_BONUS. `oculto` (opcional) =
                      {"flag", "bonus", "descricao"}: efeito que só vale (e só
                      aparece) quando a flag existir em `heroi.progresso`.
    "chave", "misterio", "material"

`preco`/`preco_venda` em Peças de Ouro (PO). `pilha_max` (opcional) limita a pilha
no inventário; sem o campo, vale PILHA_PADRAO.
"""

SLOTS = {"arma": "Arma", "armadura": "Armadura", "acessorio": "Acessório"}
ATRIBUTOS_BONUS = {"ataque": "Ataque", "defesa": "Defesa", "mana_maxima": "MP máx."}
PILHA_PADRAO = 10

ITENS = {
    "pocao_cura": {"nome": "Poção de Cura", "tipo": "cura", "valor": 50, "preco": 20},
    "pocao_mana": {"nome": "Poção de Mana", "tipo": "mana", "valor": 30, "preco": 25},
    "oleo_solar": {
        "nome": "Frasco de Óleo Solar",
        "tipo": "dano",
        "valor": 60,
        "elemento": "fogo",
        "ignorar_defesa": True,
        "pilha_max": 3,
    },
    "anel_emblema_apagado": {
        "nome": "Anel com Emblema Apagado",
        "tipo": "equipamento",
        "slot": "acessorio",
        "bonus": {},
        "oculto": {
            "flag": "anel_revelado",
            "bonus": {"defesa": 3},
            "descricao": "O corvo gravado aquece no seu dedo",
        },
        "preco_venda": 200,
        "pilha_max": 1,
    },
    "olho_safira": {"nome": "Olho de Safira", "tipo": "chave", "pilha_max": 1},
    "dente_lobo": {"nome": "Dente de Lobo", "tipo": "material"},
    "viga_madeira": {
        "nome": "Viga de Madeira",
        "tipo": "equipamento",
        "slot": "arma",
        "bonus": {"ataque": 10},
    },
    "espada_curta_ferro": {
        "nome": "Espada Curta de Ferro",
        "tipo": "equipamento",
        "slot": "arma",
        "bonus": {"ataque": 15},
    },
    "broquel_madeira": {
        "nome": "Broquel de Madeira",
        "tipo": "equipamento",
        "slot": "armadura",
        "bonus": {"defesa": 2},
        "preco": 40,
    },
    "gibao_couro": {
        "nome": "Gibão de Couro Batido",
        "tipo": "equipamento",
        "slot": "armadura",
        "bonus": {"defesa": 4},
        "preco": 150,
    },
    "couraca_guarda": {
        "nome": "Couraça do Guarda",
        "tipo": "equipamento",
        "slot": "armadura",
        "bonus": {"defesa": 6},
    },
    "amuleto_vigia": {
        "nome": "Amuleto do Vigia",
        "tipo": "equipamento",
        "slot": "acessorio",
        "bonus": {"mana_maxima": 10},
    },
    "espada_longa_aco": {
        "nome": "Espada Longa de Aço",
        "tipo": "equipamento",
        "slot": "arma",
        "bonus": {"ataque": 22},
    },
    "ficha_cobre": {"nome": "Ficha de Cobre", "tipo": "misterio", "pilha_max": 1},
    "chave_ferro": {"nome": "Chave de Ferro", "tipo": "chave", "pilha_max": 1},
    "mapa_bosque": {"nome": "Mapa do Bosque", "tipo": "chave", "pilha_max": 1},
    "chave_base_farol": {"nome": "Chave da Base do Farol", "tipo": "chave", "pilha_max": 1},
}


def nome(item_id):
    return ITENS[item_id]["nome"]


def pilha_max(item_id):
    return ITENS[item_id].get("pilha_max", PILHA_PADRAO)


def bonus(item_id, progresso=None):
    """Bônus de um equipamento; inclui o efeito oculto se a flag dele estiver no progresso."""
    item = ITENS[item_id]
    total = dict(item.get("bonus", {}))
    oculto = item.get("oculto")
    if oculto and (progresso or {}).get(oculto["flag"]):
        for atributo, valor in oculto["bonus"].items():
            total[atributo] = total.get(atributo, 0) + valor
    return total


def _txt_bonus(valores):
    return ", ".join(f"{ATRIBUTOS_BONUS[a]} +{v}" for a, v in valores.items())


def descricao(item_id, progresso=None):
    item = ITENS[item_id]
    if item["tipo"] == "cura":
        return f"Cura {item['valor']} HP"
    if item["tipo"] == "mana":
        return f"Recupera {item['valor']} MP"
    if item["tipo"] == "dano":
        elemento = item.get("elemento", "fisico").replace("fisico", "físico")
        return f"Causa {item['valor']} de dano de {elemento} (só em combate)"
    if item["tipo"] == "equipamento":
        partes = [SLOTS[item["slot"]]]
        if item.get("bonus"):
            partes.append(_txt_bonus(item["bonus"]))
        oculto = item.get("oculto")
        if oculto:
            if (progresso or {}).get(oculto["flag"]):
                partes.append(f"{oculto['descricao']}: {_txt_bonus(oculto['bonus'])}")
            else:
                partes.append("efeito desconhecido")
        return ", ".join(partes)
    return "Diversos"


def id_por_nome(nome_item):
    """Acha o ID pelo nome de exibição (para migrar saves antigos). None se não existir."""
    for item_id, item in ITENS.items():
        if item["nome"] == nome_item:
            return item_id
    return None
