"""Catálogo de habilidades. A chave é o ID estável (usado em `heroi.habilidades` e no save)."""

HABILIDADES = {
    "golpe_pesado": {
        "nome": "Golpe Pesado",
        "tipo": "fisico",
        "custo_mp": 15,
        "descricao": "Aplica toda a sua força na arma. Causa 150% do dano base.",
        "multiplicador_dano": 1.5,
    },
    "chama_sombria": {
        "nome": "Chama Sombria",
        "tipo": "magico",
        "custo_mp": 20,
        "descricao": "Conjura chamas mágicas. Causa 25 de dano mágico fixo (Ignora Defesa).",
        "dano_fixo": 25,
    },
    "folego_renovado": {
        "nome": "Fôlego Renovado",
        "tipo": "cura",
        "custo_mp": 25,
        "descricao": "Canaliza energia vital. Recupera 35 de HP.",
        "cura": 35,
    },
}


def id_por_nome(nome_hab):
    """Acha o ID pelo nome (para migrar saves antigos). None se não existir."""
    for hab_id, hab in HABILIDADES.items():
        if hab["nome"] == nome_hab:
            return hab_id
    return None
