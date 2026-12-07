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

        self.mana_maxima_base = 50
        self.mana = 50

        self.inventario = {}  # {item_id: quantidade}
        self.equipamento = {slot: None for slot in itens.SLOTS}  # {slot: item_id}
        self.dinheiro = 0  # em Peças de Ouro
        self.progresso = {}

        self.xp = 0
        self.xp_necessario = 100
        self.pontos_habilidade = 0
        self.habilidades = []  # IDs das habilidades aprendidas

    # --- equipamento ---

    def equipar(self, item_id):
        """
        Põe o item no slot dele. Se estiver no inventário, sai de lá; se não, foi
        pego direto do cenário. O item que ocupava o slot volta ao inventário.
        Devolve o item_id substituído (ou None).
        """
        slot = itens.ITENS[item_id]["slot"]
        if self.tem_item(item_id):
            self.remover_item(item_id)
        anterior = self.equipamento.get(slot)
        self.equipamento[slot] = item_id
        if anterior:
            self.adicionar_item(anterior)
        self.mana = min(self.mana, self.mana_maxima)
        return anterior

    def desequipar(self, slot):
        """Tira o item do slot e o devolve ao inventário. Devolve o item_id (ou None)."""
        item_id = self.equipamento.get(slot)
        if item_id:
            self.equipamento[slot] = None
            self.adicionar_item(item_id)
            self.mana = min(self.mana, self.mana_maxima)
        return item_id

    def equipado(self, slot):
        return self.equipamento.get(slot)

    def possui(self, item_id):
        """Tem o item no inventário ou equipado."""
        return self.tem_item(item_id) or item_id in self.equipamento.values()

    def perder_item(self, item_id):
        """Tira 1 unidade do item, equipado ou no inventário (o equipado vai primeiro)."""
        for slot, equipado in self.equipamento.items():
            if equipado == item_id:
                self.equipamento[slot] = None
                self.mana = min(self.mana, self.mana_maxima)
                return True
        return self.remover_item(item_id)

    def bonus_equipamento(self, atributo):
        return sum(
            itens.bonus(item_id, self.progresso).get(atributo, 0)
            for item_id in self.equipamento.values()
            if item_id
        )

    def calcular_ataque(self):
        return self.ataque_base + self.bonus_equipamento("ataque")

    def calcular_defesa(self):
        return self.defesa_base + self.bonus_equipamento("defesa")

    @property
    def mana_maxima(self):
        return self.mana_maxima_base + self.bonus_equipamento("mana_maxima")

    @mana_maxima.setter
    def mana_maxima(self, valor):
        self.mana_maxima_base = valor - self.bonus_equipamento("mana_maxima")

    def calcular_poder(self):
        """Atributo das magias e curas: metade da mana máxima."""
        return self.mana_maxima // 2

    # --- dinheiro (em Peças de Ouro) ---

    def adicionar_dinheiro(self, valor):
        self.dinheiro += valor

    def gastar_dinheiro(self, valor):
        if self.dinheiro < valor:
            return False
        self.dinheiro -= valor
        return True

    # --- inventário ---

    def espaco_na_pilha(self, item_id):
        return max(0, itens.pilha_max(item_id) - self.inventario.get(item_id, 0))

    def adicionar_item(self, item_id, quantidade=1):
        """Empilha até o limite do item. Devolve quantos couberam."""
        cabem = min(quantidade, self.espaco_na_pilha(item_id))
        if cabem:
            self.inventario[item_id] = self.inventario.get(item_id, 0) + cabem
        return cabem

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
            descricao = itens.descricao(item_id, self.progresso)
            lista.append((item_id, f"{itens.nome(item_id)}{sufixo} ({descricao})"))
        return lista

    def pode_usar_item(self, item_id, em_combate=False):
        """Cura e mana valem sempre; itens de dano só em combate (contra um alvo)."""
        usaveis = ("cura", "mana", "dano") if em_combate else ("cura", "mana")
        return self.tem_item(item_id) and itens.ITENS[item_id]["tipo"] in usaveis

    def recuperar_mana(self, quantidade):
        anterior = self.mana
        self.mana = min(self.mana + quantidade, self.mana_maxima)
        return self.mana - anterior

    def usar_item(self, item_id):
        if not self.tem_item(item_id):
            return "Item inválido."
        item = itens.ITENS[item_id]
        if not self.pode_usar_item(item_id):
            return f"Você não pode usar {item['nome']} agora."
        self.remover_item(item_id)
        if item["tipo"] == "mana":
            recuperada = self.recuperar_mana(item["valor"])
            return f"Você bebe a {item['nome']} e recupera {recuperada} de MP!"
        vida_recuperada = self.curar(item["valor"])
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
            "mana_maxima": self.mana_maxima_base,
            "mana": self.mana,
            "ataque_base": self.ataque_base,
            "defesa_base": self.defesa_base,
            "inventario": dict(self.inventario),
            "equipamento": dict(self.equipamento),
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
        jogador.mana_maxima_base = data.get("mana_maxima", 50)
        jogador.mana = data.get("mana", 50)
        jogador.ataque_base = data["ataque_base"]
        jogador.defesa_base = data["defesa_base"]
        jogador.inventario = _migrar_inventario(data.get("inventario", {}))
        jogador.dinheiro = _migrar_dinheiro(data.get("dinheiro", 0))
        jogador.progresso = data.get("progresso", {})
        jogador.equipamento.update(_migrar_slots(data))
        jogador.xp = data.get("xp", 0)
        jogador.xp_necessario = data.get("xp_necessario", 100)
        jogador.pontos_habilidade = data.get("pontos_habilidade", 0)
        jogador.habilidades = _migrar_habilidades(data.get("habilidades", []))
        return jogador


# --- conversão de formatos antigos do save (lista de dicts, moedas separadas, nomes) ---

# As 4 moedas da v1 viram o valor único de hoje (1 cobre antigo = 1 PO).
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


def _migrar_slots(data):
    """{slot: item_id} do save; aceita o formato antigo `arma_equipada`/`armadura_equipada`."""
    if "equipamento" in data:
        bruto = data["equipamento"]
    else:
        bruto = {
            "arma": _migrar_equipamento(data.get("arma_equipada")),
            "armadura": _migrar_equipamento(data.get("armadura_equipada")),
        }
    return {
        slot: item_id
        for slot, item_id in bruto.items()
        if slot in itens.SLOTS and item_id in itens.ITENS
    }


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


ARTIGOS = {"o": ("o", "a"), "um": ("um", "uma"), "no": ("no", "na")}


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
        eventos=None,
        modificadores=None,
        foge_com=None,
        msg_fuga="A criatura recua e desaparece antes que você a alcance.",
        genero="masculino",
        nome_proprio=False,
        msg_entrada=None,
    ):
        super().__init__(nome, level, vida_maxima, ataque_base, defesa_base)
        self.acoes = list(acoes or [])
        self.afinidades = dict(afinidades or {})  # {elemento: multiplicador}
        self.eventos = list(eventos or [])
        self.modificadores = list(modificadores or [])
        self.foge_com = foge_com  # fração da vida em que foge (None: luta até o fim)
        self.msg_fuga = msg_fuga
        self.analisado = False
        self.xp_recompensa = xp_recompensa
        self.msg_derrota = msg_derrota
        self.nome_conhecido = nome_conhecido
        self.genero = genero  # do nome ("feminino" para "a Aberração")
        self.nome_proprio = nome_proprio  # nome de pessoa: sem artigo ("Heitor")
        self.msg_entrada = msg_entrada  # abre a luta no lugar de "<um X> surge das sombras..."
        # estado da luta
        self.bonus = {}  # {"ataque"|"defesa": valor} vindo dos modificadores ativos
        self.ativos = []  # nomes dos modificadores ativos ("Em Guarda")
        self.exposto = False  # defesa 0 nesta rodada (ex.: luz do Farol)
        self.eventos_disparados = set()
        self.itens_roubados = []

    def calcular_ataque(self):
        return self.ataque_base + self.bonus.get("ataque", 0)

    def calcular_defesa(self):
        if self.exposto:
            return 0
        return self.defesa_base + self.bonus.get("defesa", 0)

    def nome_exibido(self):
        return self._exibicao()[0]

    def _exibicao(self):
        """(nome, gênero, nome_proprio) do que o herói vê: antes de Analisar, uma Figura Sombria."""
        if self.analisado or self.nome_conhecido:
            return self.nome, self.genero, self.nome_proprio
        return "Figura Sombria", "feminino", False

    def chamado(self, forma="o", maiuscula=False):
        """Nome com artigo concordando em gênero. `forma`: "o" (o/a), "um" (um/uma) ou
        "no" (no/na). Nomes próprios não levam artigo ("Heitor", "em Heitor")."""
        nome, genero, proprio = self._exibicao()
        if proprio:
            texto = f"em {nome}" if forma == "no" else nome
        else:
            artigo = ARTIGOS[forma][genero == "feminino"]
            texto = f"{artigo} {nome}"
        return texto[0].upper() + texto[1:] if maiuscula else texto

    def flexao(self, masculino, feminino):
        """Palavra que concorda com o nome exibido (ex.: atordoado/atordoada)."""
        return feminino if self._exibicao()[1] == "feminino" else masculino
