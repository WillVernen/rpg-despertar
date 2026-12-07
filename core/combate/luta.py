"""A luta interativa: menu de ações, narração e o laço de turnos. As contas ficam em `regras`."""

import random
import time

from core import ui
from core.combate.regras import (
    ELEMENTOS,
    afinidade,
    defender,
    escolher_acao_inimigo,
    fraquezas_e_resistencias,
    golpear,
    perde_a_vez,
    resolver_turno_inimigo,
    usar_habilidade,
    usar_item_de_dano,
)
from core.combate.roteiro import (
    aplicar_modificadores,
    avisos_do_turno,
    encerrar_rodada,
    iniciar_turno,
    inimigo_foge,
)
from core.dados import itens, moedas
from core.dados.habilidades import HABILIDADES

ACOES_COMBATE = {
    "1": "Atacar",
    "2": "Habilidade / Magia",
    "3": "Defender",
    "4": "Usar Item",
    "5": "Fugir",
    "6": "Verificar Status (Ação Livre)",
    "7": "Analisar Inimigo (gasta o turno)",
}

VOLTAR_BATALHA = "(Pressione ENTER para voltar à batalha)"
CHANCE_FUGA = 50  # %

STATUS = {"sangramento": "Sangrando", "atordoado": "Atordoado"}
STATUS_FEMININO = {"atordoado": "Atordoada"}


def iniciar_combate(heroi, inimigo, batalha_tutorial=False, emboscada=False):
    """Conduz a luta. Devolve "vitoria", "derrota", "fuga" (o herói fugiu) ou "inimigo_fugiu"
    (inimigo com `foge_com`; o que ele roubou fica em `inimigo.itens_roubados`).
    Status somem ao fim da luta."""
    heroi.status.clear()
    try:
        return _Luta(heroi, inimigo, batalha_tutorial).lutar(emboscada)
    finally:
        heroi.status.clear()


class _Luta:
    def __init__(self, heroi, inimigo, tutorial):
        self.heroi = heroi
        self.inimigo = inimigo
        self.tutorial = tutorial
        self.defendendo = False
        self.acoes = {
            "1": self._atacar,
            "2": self._habilidade,
            "3": self._defender,
            "4": self._usar_item,
            "5": self._fugir,
            "6": self._ver_status,
            "7": self._analisar,
        }

    # --- laço principal ---

    def lutar(self, emboscada):
        heroi, inimigo = self.heroi, self.inimigo
        ui.limpar()
        self._abertura(emboscada)

        turno, turno_iniciado = 1, 0
        intencao = escolher_acao_inimigo(inimigo)
        while heroi.esta_vivo() and inimigo.esta_vivo() and not inimigo_foge(inimigo):
            if turno_iniciado != turno:
                turno_iniciado = turno
                for evento in iniciar_turno(inimigo, turno):
                    ui.narrar(evento["texto"])
            self._painel(turno, intencao)

            self.defendendo = False
            if perde_a_vez(heroi):
                ui.narrar("Sua cabeça ainda gira com o impacto. Você não consegue agir neste turno!")
                gasto = True
            else:
                escolha = ui.escolher(
                    None,
                    ACOES_COMBATE,
                    prompt="Escolha sua ação (1-7): ",
                    msg_invalida="Ação inválida. A tensão atrapalha sua mente.",
                )
                ui.limpar()
                gasto = self.acoes[escolha]()
            if gasto == "fuga":
                return "fuga"
            if not gasto:
                continue

            if inimigo.esta_vivo() and not inimigo_foge(inimigo):
                time.sleep(1)
                self._turno_inimigo(intencao)
                intencao = escolher_acao_inimigo(inimigo)
            self._fim_da_rodada()
            turno += 1

        return self._desfecho()

    def _abertura(self, emboscada):
        heroi, inimigo = self.heroi, self.inimigo
        if emboscada:
            ui.narrar(f"Você salta das sombras e embosca {inimigo.chamado()}!")
            dano, critico = golpear(heroi, inimigo)
            ui.narrar(
                f"Seu ataque surpresa {_com_arma(heroi)} causa {dano} de dano imediato!"
                + _txt_critico(critico)
                + _txt_afinidade(inimigo, "fisico")
            )
            time.sleep(1)
        elif inimigo.msg_entrada:
            ui.narrar(inimigo.msg_entrada)
        else:
            ui.narrar(f"{inimigo.chamado('um', maiuscula=True)} surge das sombras e bloqueia o seu caminho!")

        for mod in aplicar_modificadores(inimigo, getattr(heroi, "progresso", {})):
            ui.narrar(f"[{mod['nome']}] {mod['texto']}")

    def _painel(self, turno, intencao):
        heroi, inimigo = self.heroi, self.inimigo
        ui.mostrar()
        ui.cabecalho(f"TURNO {turno}")
        ui.mostrar(
            f" {heroi.nome}: {ui.cor_vida(heroi.vida, heroi.vida_maxima)} HP | "
            f"{ui.cor(f'{heroi.mana}/{heroi.mana_maxima}', 'magia')} MP{_txt_status(heroi)}"
        )
        extras = f"{_txt_status(inimigo)}{_txt_ativos(inimigo)}"
        if inimigo.analisado:
            ui.mostrar(f" {inimigo.nome}: {ui.cor_vida(inimigo.vida, inimigo.vida_maxima)} HP{extras}")
            ui.mostrar(f" {_txt_fraquezas(inimigo)}")
        else:
            ui.mostrar(f" {inimigo.nome_exibido()}: ???/??? HP{extras}")
        ui.separador()
        ui.mostrar(ui.cor(f" > {intencao['intencao']}", "perigo"))
        for aviso in avisos_do_turno(inimigo, turno):
            ui.mostrar(ui.cor(f" > {aviso}", "aviso"))

    def _desfecho(self):
        if not self.heroi.esta_vivo():
            ui.narrar("\nSua visão escurece... O frio do chão é a última coisa que você sente antes do fim.")
            time.sleep(3)
            return "derrota"
        if inimigo_foge(self.inimigo):
            ui.narrar("\n" + self.inimigo.msg_fuga)
            time.sleep(3)
            return "inimigo_fugiu"
        ui.narrar("\n" + self.inimigo.msg_derrota)
        time.sleep(3)
        return "vitoria"

    # --- ações do herói: devolvem True (gastou o turno), False (não gastou) ou "fuga" ---

    def _atacar(self):
        dano, critico = golpear(self.heroi, self.inimigo)
        ui.narrar(
            f"Você ataca {self.inimigo.chamado()} {_com_arma(self.heroi)} e causa {dano} de dano!"
            + _txt_critico(critico)
            + _txt_afinidade(self.inimigo, "fisico")
        )
        return True

    def _habilidade(self):
        heroi, inimigo = self.heroi, self.inimigo
        if not heroi.habilidades:
            ui.mostrar("Você ainda não aprendeu nenhuma habilidade.")
            ui.pausar(VOLTAR_BATALHA)
            return False

        opcoes = {
            str(i + 1): f"{HABILIDADES[hab_id]['nome']} ({HABILIDADES[hab_id]['custo_mp']} MP)"
            for i, hab_id in enumerate(heroi.habilidades)
        }
        opcoes["0"] = "Voltar"
        escolha = ui.escolher("SUAS HABILIDADES", opcoes, prompt="Escolha a habilidade: ")
        ui.limpar()
        if escolha == "0":
            ui.mostrar("Ação cancelada.")
            return False

        detalhes = HABILIDADES[heroi.habilidades[int(escolha) - 1]]
        nome = detalhes["nome"]
        if heroi.mana < detalhes["custo_mp"]:
            ui.mostrar(f"MP insuficiente! {nome} requer {detalhes['custo_mp']} MP.")
            return False

        heroi.mana -= detalhes["custo_mp"]
        resultado = usar_habilidade(heroi, inimigo, detalhes)
        if detalhes["tipo"] == "cura":
            ui.narrar(
                f"Você foca sua energia e usa {nome}! Recuperou {resultado['cura']} HP!"
                + (" Seu corpo se livra das condições." if detalhes.get("purificar") else "")
            )
            return True
        elemento = detalhes.get("elemento", "fisico")
        ui.narrar(
            f"Você usa {nome}! O golpe de {ELEMENTOS[elemento]} causa {resultado['dano']} de dano!"
            + _txt_critico(resultado["critico"])
            + _txt_afinidade(inimigo, elemento)
        )
        if resultado["status"] == "atordoado":
            ui.narrar(
                f"{inimigo.chamado(maiuscula=True)} cambaleia, "
                f"{inimigo.flexao('atordoado', 'atordoada')}!"
            )
        return True

    def _defender(self):
        self.defendendo = True
        mana = defender(self.heroi)
        texto = "Você firma os pés e ergue a guarda, à espera do próximo golpe."
        if mana:
            texto += f" Respira fundo e recupera {mana} MP."
        ui.narrar(texto)
        return True

    def _usar_item(self):
        heroi, inimigo = self.heroi, self.inimigo
        lista = heroi.listar_inventario()
        if not lista:
            ui.mostrar("Seu inventário está vazio.")
            ui.pausar(VOLTAR_BATALHA)
            return False

        opcoes = {str(i + 1): rotulo for i, (_, rotulo) in enumerate(lista)}
        opcoes["0"] = "Cancelar"
        escolha = ui.escolher("INVENTÁRIO", opcoes, prompt="Escolha o número do item: ")
        if escolha == "0":
            ui.mostrar("Ação cancelada.")
            return False

        item_id = lista[int(escolha) - 1][0]
        if not heroi.pode_usar_item(item_id, em_combate=True):
            ui.narrar(heroi.usar_item(item_id))
            ui.pausar(VOLTAR_BATALHA)
            return False
        if itens.ITENS[item_id]["tipo"] != "dano":
            ui.narrar(heroi.usar_item(item_id))
            return True
        elemento = itens.ITENS[item_id].get("elemento", "fisico")
        dano, critico = usar_item_de_dano(heroi, inimigo, item_id)
        ui.narrar(
            f"Você arremessa o {itens.nome(item_id)} {inimigo.chamado('no')}: "
            f"{dano} de dano de {ELEMENTOS[elemento]}!"
            + _txt_critico(critico)
            + _txt_afinidade(inimigo, elemento)
        )
        return True

    def _fugir(self):
        if self.tutorial:
            ui.narrar("Você tenta correr, mas as paredes estreitas e a escuridão bloqueiam sua fuga!")
            ui.narrar("Esta é uma luta pela sobrevivência. Fugir não é uma opção!")
            return True
        ui.narrar("Você dá as costas para o perigo e tenta correr desesperadamente...")
        time.sleep(1)
        if random.randint(1, 100) <= CHANCE_FUGA:
            ui.narrar("Você consegue despistar a criatura e escapar com vida... desta vez!")
            time.sleep(2)
            return "fuga"
        inimigo = self.inimigo
        ui.narrar(
            f"{inimigo.chamado(maiuscula=True)} é mais {inimigo.flexao('rápido', 'rápida')} "
            "e bloqueia sua rota de fuga!"
        )
        return True

    def _ver_status(self):
        mostrar_status(self.heroi)
        ui.pausar(VOLTAR_BATALHA)
        return False

    def _analisar(self):
        inimigo = self.inimigo
        inimigo.analisado = True
        ui.mostrar("\n--- ANALISANDO O INIMIGO ---")
        ui.mostrar("Você baixa a guarda por um instante e estuda a criatura com atenção.")
        ui.mostrar(f"É {inimigo.chamado('um')} (Level {inimigo.level})!")
        ui.mostrar(f"HP Atual: {inimigo.vida}/{inimigo.vida_maxima}")
        ui.mostrar(
            f"Força de Ataque: {inimigo.calcular_ataque()} | Defesa: {inimigo.calcular_defesa()}"
        )
        ui.mostrar(_txt_fraquezas(inimigo))
        return True

    # --- vez do inimigo e fim da rodada ---

    def _turno_inimigo(self, intencao):
        heroi, inimigo = self.heroi, self.inimigo
        quem = inimigo.chamado(maiuscula=True)
        resultado = resolver_turno_inimigo(inimigo, heroi, intencao, self.defendendo)
        if resultado["atordoado"]:
            ui.narrar(
                f"\n{quem} ainda está {inimigo.flexao('atordoado', 'atordoada')} e não consegue agir!"
            )
            return
        texto = f"\n{quem} {intencao['golpe']}"
        if intencao.get("multiplicador", 1.0) <= 0:
            texto += "."
        elif self.defendendo:
            texto += f", mas sua guarda absorve parte do impacto: {resultado['dano']} de dano."
        else:
            texto += f", causando {resultado['dano']} de dano!"
        ui.narrar(texto + _txt_critico(resultado["critico"]))
        if resultado["roubado"]:
            ui.narrar(f"Quando você percebe, o {itens.nome(resultado['roubado'])} já não está com você!")
        elif resultado["roubo_bloqueado"]:
            ui.narrar("Sua guarda firme não deixa brecha: a mão que vinha em sua direção se fecha no vazio.")
        elif intencao.get("roubar"):
            ui.narrar(f"{quem} não encontra nada que lhe interesse.")
        if resultado["status"] == "sangramento":
            ui.narrar("O ferimento é fundo. Você começa a sangrar!")
        elif resultado["status"] == "atordoado":
            ui.narrar("O impacto te tira o ar e turva sua visão. Você vai perder a próxima ação!")
        elif resultado["status_bloqueado"]:
            ui.narrar("Sua guarda firme evita o pior.")
        time.sleep(1)

    def _fim_da_rodada(self):
        dano_heroi, dano_inimigo = encerrar_rodada(self.heroi, self.inimigo)
        if dano_heroi:
            ui.narrar(f"Você perde {dano_heroi} HP com o sangramento.")
        if dano_inimigo:
            ui.narrar(
                f"{self.inimigo.chamado(maiuscula=True)} perde {dano_inimigo} HP com o sangramento."
            )


# --- textos ---


def mostrar_status(heroi):
    ui.mostrar("\n--- SEU STATUS ---")
    ui.mostrar(f"Nome: {heroi.nome} | Level: {heroi.level} ({heroi.xp}/{heroi.xp_necessario} XP)")
    ui.mostrar(f"Pontos de Habilidade: {heroi.pontos_habilidade}")
    ui.mostrar(f"HP: {heroi.vida}/{heroi.vida_maxima} | MP: {heroi.mana}/{heroi.mana_maxima}")
    ui.mostrar(
        f"Ataque Total: {heroi.calcular_ataque()} | Defesa: {heroi.calcular_defesa()} | "
        f"Poder: {heroi.calcular_poder()}"
    )
    if heroi.status:
        condicoes = ", ".join(f"{_nome_status(heroi, s)} ({t})" for s, t in heroi.status.items())
        ui.mostrar(f"Condições: {condicoes}")
    for slot, rotulo in itens.SLOTS.items():
        item_id = heroi.equipado(slot)
        ui.mostrar(f"{rotulo}: {itens.nome(item_id) if item_id else 'Nenhum'}")
    ui.mostrar(f"Dinheiro: {moedas.formatar(heroi.dinheiro)}")


def _com_arma(heroi):
    arma = heroi.equipado("arma")
    return f"com sua {itens.nome(arma)}" if arma else "com as mãos livres"


def _txt_critico(critico):
    return ui.cor(" CRÍTICO!", "aviso") if critico else ""


def _txt_afinidade(alvo, elemento):
    fator = afinidade(alvo, elemento)
    if fator > 1:
        return " Você acerta um ponto fraco!"
    if fator < 1:
        return " A criatura resiste ao golpe."
    return ""


def _nome_status(personagem, status_id):
    nome = STATUS[status_id]
    return ui.g(personagem, nome, STATUS_FEMININO.get(status_id, nome))


def _txt_status(personagem):
    if not personagem.status:
        return ""
    return " [" + ", ".join(_nome_status(personagem, s) for s in personagem.status) + "]"


def _txt_ativos(inimigo):
    return "".join(f" [{nome}]" for nome in inimigo.ativos)


def _txt_fraquezas(inimigo):
    fraquezas, resistencias = fraquezas_e_resistencias(inimigo)
    return (
        f"Fraquezas: {', '.join(fraquezas) or 'nenhuma aparente'} | "
        f"Resistências: {', '.join(resistencias) or 'nenhuma aparente'}"
    )
