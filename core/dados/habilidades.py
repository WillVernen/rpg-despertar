"""
Catálogo de habilidades. A chave é o ID estável (usado em `heroi.habilidades` e no save).

Campos:
    tipo            "dano" ou "cura"
    atributo        "ataque" ou "poder" (Jogador.calcular_poder: metade da mana máxima)
    multiplicador   valor = atributo × multiplicador (a habilidade cresce com o personagem)
    elemento        "fisico", "fogo" ou "sombra" (só para dano; ver afinidades em inimigos.py)
    ignorar_defesa  opcional
    status          opcional: {"id", "turnos", "chance"} aplicado no alvo
"""

HABILIDADES = {
    "golpe_pesado": {
        "nome": "Golpe Pesado",
        "tipo": "dano",
        "elemento": "fisico",
        "custo_mp": 15,
        "atributo": "ataque",
        "multiplicador": 1.5,
        "status": {"id": "atordoado", "turnos": 1, "chance": 0.35},
        "descricao": "Aplica toda a sua força na arma: 150% do Ataque. Pode atordoar o alvo.",
    },
    "chama_sombria": {
        "nome": "Chama Sombria",
        "tipo": "dano",
        "elemento": "fogo",
        "custo_mp": 20,
        "atributo": "poder",
        "multiplicador": 1.0,
        "ignorar_defesa": True,
        "descricao": "Conjura chamas mágicas: dano de fogo igual ao seu Poder. Ignora defesa.",
    },
    "folego_renovado": {
        "nome": "Fôlego Renovado",
        "tipo": "cura",
        "custo_mp": 25,
        "atributo": "poder",
        "multiplicador": 1.4,
        "descricao": "Canaliza energia vital: recupera 140% do seu Poder em HP.",
    },
}


def id_por_nome(nome_hab):
    """Acha o ID pelo nome (para migrar saves antigos). None se não existir."""
    for hab_id, hab in HABILIDADES.items():
        if hab["nome"] == nome_hab:
            return hab_id
    return None
