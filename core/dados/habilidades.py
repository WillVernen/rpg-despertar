"""
Catálogo de habilidades. A chave é o ID estável (usado em `heroi.habilidades` e no save).

A árvore tem 3 ramos (RAMOS) × 3 níveis. Aprender custa `nivel` PH e exige a
habilidade de `requisito` (o nível anterior do mesmo ramo).

Campos:
    ramo, nivel     posição na árvore
    requisito       ID exigido antes (None no nível 1)
    tipo            "dano" ou "cura"
    atributo        "ataque" ou "poder" (Jogador.calcular_poder: metade da mana máxima)
    multiplicador   valor = atributo × multiplicador (a habilidade cresce com o personagem)
    elemento        "fisico", "fogo" ou "sombra" (só para dano; ver afinidades em inimigos.py)
    ignorar_defesa  opcional
    status          opcional: {"id", "turnos", "chance"} aplicado no alvo
    purificar       opcional (cura): remove os status do herói
"""

RAMOS = {
    "lamina": {"nome": "Lâmina", "descricao": "Golpes de arma que derrubam e ferem."},
    "chama": {"nome": "Chama", "descricao": "Magia de fogo e sombra que atravessa armaduras."},
    "vigilia": {"nome": "Vigília", "descricao": "Fôlego e cura para aguentar a luta longa."},
}

HABILIDADES = {
    # --- Lâmina ---
    "golpe_pesado": {
        "nome": "Golpe Pesado",
        "ramo": "lamina",
        "nivel": 1,
        "requisito": None,
        "tipo": "dano",
        "elemento": "fisico",
        "custo_mp": 15,
        "atributo": "ataque",
        "multiplicador": 1.5,
        "status": {"id": "atordoado", "turnos": 1, "chance": 0.35},
        "descricao": "Aplica toda a sua força na arma: 150% do Ataque. Pode atordoar o alvo.",
    },
    "corte_profundo": {
        "nome": "Corte Profundo",
        "ramo": "lamina",
        "nivel": 2,
        "requisito": "golpe_pesado",
        "tipo": "dano",
        "elemento": "fisico",
        "custo_mp": 15,
        "atributo": "ataque",
        "multiplicador": 1.2,
        "status": {"id": "sangramento", "turnos": 3, "chance": 0.8},
        "descricao": "Um talho largo: 120% do Ataque. Costuma deixar o alvo sangrando.",
    },
    "golpe_esmagador": {
        "nome": "Golpe Esmagador",
        "ramo": "lamina",
        "nivel": 3,
        "requisito": "corte_profundo",
        "tipo": "dano",
        "elemento": "fisico",
        "custo_mp": 30,
        "atributo": "ataque",
        "multiplicador": 2.2,
        "ignorar_defesa": True,
        "status": {"id": "atordoado", "turnos": 1, "chance": 0.5},
        "descricao": "Esmaga a guarda do alvo: 220% do Ataque, ignora defesa. Pode atordoar.",
    },
    # --- Chama ---
    "chama_sombria": {
        "nome": "Chama Sombria",
        "ramo": "chama",
        "nivel": 1,
        "requisito": None,
        "tipo": "dano",
        "elemento": "fogo",
        "custo_mp": 20,
        "atributo": "poder",
        "multiplicador": 1.0,
        "ignorar_defesa": True,
        "descricao": "Conjura chamas mágicas: dano de fogo igual ao seu Poder. Ignora defesa.",
    },
    "lanca_sombra": {
        "nome": "Lança de Sombra",
        "ramo": "chama",
        "nivel": 2,
        "requisito": "chama_sombria",
        "tipo": "dano",
        "elemento": "sombra",
        "custo_mp": 20,
        "atributo": "poder",
        "multiplicador": 1.3,
        "descricao": "Uma lança de escuridão: dano de sombra igual a 130% do seu Poder.",
    },
    "inferno": {
        "nome": "Inferno",
        "ramo": "chama",
        "nivel": 3,
        "requisito": "lanca_sombra",
        "tipo": "dano",
        "elemento": "fogo",
        "custo_mp": 35,
        "atributo": "poder",
        "multiplicador": 1.8,
        "ignorar_defesa": True,
        "descricao": "Engole o alvo em fogo: 180% do seu Poder. Ignora defesa.",
    },
    # --- Vigília ---
    "folego_renovado": {
        "nome": "Fôlego Renovado",
        "ramo": "vigilia",
        "nivel": 1,
        "requisito": None,
        "tipo": "cura",
        "custo_mp": 25,
        "atributo": "poder",
        "multiplicador": 1.4,
        "descricao": "Canaliza energia vital: recupera 140% do seu Poder em HP.",
    },
    "purificar": {
        "nome": "Purificar",
        "ramo": "vigilia",
        "nivel": 2,
        "requisito": "folego_renovado",
        "tipo": "cura",
        "custo_mp": 20,
        "atributo": "poder",
        "multiplicador": 0.8,
        "purificar": True,
        "descricao": "Limpa o corpo: remove sangramento e atordoamento e recupera 80% do Poder em HP.",
    },
    "segundo_folego": {
        "nome": "Segundo Fôlego",
        "ramo": "vigilia",
        "nivel": 3,
        "requisito": "purificar",
        "tipo": "cura",
        "custo_mp": 40,
        "atributo": "poder",
        "multiplicador": 2.5,
        "descricao": "Quando tudo parece perdido: recupera 250% do seu Poder em HP.",
    },
}


def do_ramo(ramo_id):
    """IDs das habilidades do ramo, do nível 1 ao 3."""
    ids = [hab_id for hab_id, hab in HABILIDADES.items() if hab["ramo"] == ramo_id]
    return sorted(ids, key=lambda hab_id: HABILIDADES[hab_id]["nivel"])


def custo_ph(hab_id):
    return HABILIDADES[hab_id]["nivel"]


def id_por_nome(nome_hab):
    """Acha o ID pelo nome (para migrar saves antigos). None se não existir."""
    for hab_id, hab in HABILIDADES.items():
        if hab["nome"] == nome_hab:
            return hab_id
    return None
