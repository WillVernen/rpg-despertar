from core.dados import habilidades, itens

# Mitigação percentual: dano * K / (K + defesa). Defesa 10 corta metade do dano.
CONSTANTE_DEFESA = 10


class Personagem:
    chance_critico = 0.05

    def __init__(self, nome, level, vida_maxima, ataque_base, defesa_base):
        self.nome = nome
        self.level = level
        self.vida_maxima = vida_maxima
        self.vida = vida_maxima
        self.ataque_base = ataque_base
        self.defesa_base = defesa_base
        self.status = {}  # {status_id: turnos restantes}; só vale durante o combate

    def esta_vivo(self):
        return self.vida > 0

    def calcular_defesa(self):
        return self.defesa_base

    def calcular_ataque(self):
        return self.ataque_base

    def receber_dano(self, dano, ignorar_defesa=False):
        """Aplica o dano já mitigado pela defesa. Todo golpe que acerta tira pelo menos 1."""
        if dano <= 0:
            return 0
        defesa = 0 if ignorar_defesa else max(0, self.calcular_defesa())
        dano_real = max(1, round(dano * CONSTANTE_DEFESA / (CONSTANTE_DEFESA + defesa)))
        dano_real = min(dano_real, self.vida)
        self.vida -= dano_real
        return dano_real

    def curar(self, quantidade):
        vida_anterior = self.vida
        self.vida = min(self.vida + quantidade, self.vida_maxima)
        return self.vida - vida_anterior


class Jogador(Personagem):
    chance_critico = 0.10

    def __init__(self, nome, genero="masculino"):
        super().__init__(nome, level=1, vida_maxima=100, ataque_base=5, defesa_base=0)
        self.genero = genero

        self.mana_maxima = 50
        self.mana = 50

        self.inventario = {}  # {item_id: quantidade}
        self.arma_equipada = None  # item_id
        self.armadura_equipada = None  # item_id
        self.dinheiro = 0  # em peças de cobre
        self.progresso = {}

        self.xp = 0
        self.xp_necessario = 100
        self.pontos_habilidade = 0
        self.habilidades = []  # IDs das habilidades aprendidas

    # --- equipamento ---

    def equipar_arma(self, item_id):
        self.arma_equipada = item_id

    def equipar_armadura(self, item_id):
        self.armadura_equipada = item_id

    def calcular_ataque(self):
        if self.arma_equipada:
            return self.ataque_base + itens.ITENS[self.arma_equipada]["bonus"]
        return self.ataque_base

    def calcular_defesa(self):
        if self.armadura_equipada:
            return self.defesa_base + itens.ITENS[self.armadura_equipada]["bonus"]
        return self.defesa_base

    def calcular_poder(self):
        """Atributo das magias e curas: metade da mana máxima."""
        return self.mana_maxima // 2

    # --- dinheiro (em cobre) ---

    def adicionar_dinheiro(self, cobre):
        self.dinheiro += cobre

    def gastar_dinheiro(self, cobre):
        if self.dinheiro < cobre:
            return False
        self.dinheiro -= cobre
        return True

    # --- inventário ---

    def adicionar_item(self, item_id, quantidade=1):
        self.inventario[item_id] = self.inventario.get(item_id, 0) + quantidade

    def remover_item(self, item_id, quantidade=1):
        if self.inventario.get(item_id, 0) < quantidade:
            return False
        self.inventario[item_id] -= quantidade
        if self.inventario[item_id] == 0:
            del self.inventario[item_id]
        return True

    def tem_item(self, item_id):
        return self.inventario.get(item_id, 0) > 0

    def listar_inventario(self):
        """Lista [(item_id, rótulo)] na ordem do inventário, para menus."""
        lista = []
        for item_id, qtd in self.inventario.items():
            sufixo = f" x{qtd}" if qtd > 1 else ""
            lista.append((item_id, f"{itens.nome(item_id)}{sufixo} ({itens.descricao(item_id)})"))
        return lista

    def pode_usar_item(self, item_id):
        return self.tem_item(item_id) and itens.ITENS[item_id]["tipo"] == "cura"

    def usar_item(self, item_id):
        if not self.tem_item(item_id):
            return "Item inválido."
        item = itens.ITENS[item_id]
        if item["tipo"] != "cura":
            return f"Você não pode usar {item['nome']} agora."
        vida_recuperada = self.curar(item["valor"])
        self.remover_item(item_id)
        return f"Você bebe a {item['nome']} e recupera {vida_recuperada} de HP!"

    def ganhar_xp(self, quantidade):
        self.xp += quantidade
        mensagens = [f"Você recebeu {quantidade} de XP!"]

        while self.xp >= self.xp_necessario:
            self.xp -= self.xp_necessario
            self.level += 1
            self.xp_necessario = int(self.xp_necessario * 1.5)

            self.vida_maxima += 20
            self.mana_maxima += 10
            self.vida = self.vida_maxima
            self.mana = self.mana_maxima
            self.ataque_base += 2
            self.pontos_habilidade += 1

            mensagens.append(f"\n🌟 PARABÉNS! Você alcançou o Level {self.level}! 🌟")
            mensagens.append(
                f"HP Máximo: {self.vida_maxima} | MP Máximo: {self.mana_maxima} | Ataque: {self.ataque_base}"
            )
            mensagens.append("Sua saúde e energia foram totalmente restauradas!")
            mensagens.append("Você ganhou 1 Ponto de Habilidade (PH)!")

        return mensagens

    def to_dict(self):
        return {
            "nome": self.nome,
            "genero": self.genero,
            "level": self.level,
            "vida_maxima": self.vida_maxima,
            "vida": self.vida,
            "mana_maxima": self.mana_maxima,
            "mana": self.mana,
            "ataque_base": self.ataque_base,
            "defesa_base": self.defesa_base,
            "inventario": dict(self.inventario),
            "arma_equipada": self.arma_equipada,
            "armadura_equipada": self.armadura_equipada,
            "dinheiro": self.dinheiro,
            "progresso": self.progresso,
            "xp": self.xp,
            "xp_necessario": self.xp_necessario,
            "pontos_habilidade": self.pontos_habilidade,
            "habilidades": list(self.habilidades),
        }

    @classmethod
    def from_dict(cls, data):
        jogador = cls(data["nome"], data.get("genero", "masculino"))
        jogador.level = data["level"]
        jogador.vida_maxima = data["vida_maxima"]
        jogador.vida = data["vida"]
        jogador.mana_maxima = data.get("mana_maxima", 50)
        jogador.mana = data.get("mana", 50)
        jogador.ataque_base = data["ataque_base"]
        jogador.defesa_base = data["defesa_base"]
        jogador.inventario = _migrar_inventario(data.get("inventario", {}))
        jogador.arma_equipada = _migrar_equipamento(data.get("arma_equipada"))
        jogador.armadura_equipada = _migrar_equipamento(data.get("armadura_equipada"))
        jogador.dinheiro = _migrar_dinheiro(data.get("dinheiro", 0))
        jogador.progresso = data.get("progresso", {})
        jogador.xp = data.get("xp", 0)
        jogador.xp_necessario = data.get("xp_necessario", 100)
        jogador.pontos_habilidade = data.get("pontos_habilidade", 0)
        jogador.habilidades = _migrar_habilidades(data.get("habilidades", []))
        return jogador


# --- conversão de formatos antigos do save (lista de dicts, moedas separadas, nomes) ---

_VALOR_MOEDA_V1 = {"cobre": 1, "prata": 10, "ouro": 100, "platina": 1000}


def _migrar_inventario(valor):
    if isinstance(valor, dict):
        return {item_id: int(qtd) for item_id, qtd in valor.items() if item_id in itens.ITENS}
    inventario = {}
    for item in valor:
        item_id = itens.id_por_nome(item["nome"])
        if item_id:
            inventario[item_id] = inventario.get(item_id, 0) + 1
    return inventario


def _migrar_equipamento(valor):
    if isinstance(valor, dict):
        return itens.id_por_nome(valor["nome"])
    return valor if valor in itens.ITENS else None


def _migrar_dinheiro(valor):
    if isinstance(valor, dict):
        return sum(qtd * _VALOR_MOEDA_V1.get(moeda, 0) for moeda, qtd in valor.items())
    return int(valor)


def _migrar_habilidades(lista):
    ids = []
    for hab in lista:
        hab_id = hab if hab in habilidades.HABILIDADES else habilidades.id_por_nome(hab)
        if hab_id and hab_id not in ids:
            ids.append(hab_id)
    return ids


class Inimigo(Personagem):
    def __init__(
        self,
        nome,
        level,
        vida_maxima,
        ataque_base,
        defesa_base,
        xp_recompensa=0,
        msg_derrota="A criatura tomba e não se levanta mais.",
        nome_conhecido=False,
        acoes=None,
        afinidades=None,
    ):
        super().__init__(nome, level, vida_maxima, ataque_base, defesa_base)
        self.acoes = list(acoes or [])
        self.afinidades = dict(afinidades or {})  # {elemento: multiplicador}
        self.analisado = False
        self.xp_recompensa = xp_recompensa
        self.msg_derrota = msg_derrota
        self.nome_conhecido = nome_conhecido

    def nome_exibido(self):
        if self.analisado or self.nome_conhecido:
            return self.nome
        return "Figura Sombria"
