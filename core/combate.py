import time
import random
from core import ui
from core.dados import itens, moedas
from core.dados.habilidades import HABILIDADES
from core.dados.inimigos import ACAO_PADRAO

ACOES_COMBATE = {
    "1": "Atacar",
    "2": "Habilidade / Magia",
    "3": "Defender",
    "4": "Usar Item",
    "5": "Fugir",
    "6": "Verificar Status (Ação Livre)",
    "7": "Analisar Inimigo (Ação Livre)",
}

VOLTAR_BATALHA = "(Pressione ENTER para voltar à batalha)"

VARIACAO_DANO = 0.15  # ±15% em todo golpe
MULT_CRITICO = 1.5
REDUCAO_DEFENDER = 0.5  # Defender corta metade do próximo golpe inimigo
MANA_DEFENDER = 0.10  # e recupera 10% da mana máxima


# --- regras puras (sem I/O; usadas pelo jogo e por tools/simular.py) ---


def rolar_dano(valor, chance_critico=0.0, rng=random):
    """Aplica a variação de ±15% e testa o crítico. Devolve (dano, critico)."""
    dano = valor * rng.uniform(1 - VARIACAO_DANO, 1 + VARIACAO_DANO)
    critico = rng.random() < chance_critico
    if critico:
        dano *= MULT_CRITICO
    return max(1, round(dano)), critico


def golpear(atacante, alvo, valor=None, ignorar_defesa=False, reducao=0.0, rng=random):
    """Rola o dano de `atacante` (ou de `valor`) e aplica em `alvo`. Devolve (dano_causado, critico)."""
    if valor is None:
        valor = atacante.calcular_ataque()
    dano, critico = rolar_dano(valor, atacante.chance_critico, rng)
    if reducao:
        dano = max(1, round(dano * (1 - reducao)))
    return alvo.receber_dano(dano, ignorar_defesa=ignorar_defesa), critico


def defender(heroi):
    """Recupera parte da mana. A redução de dano é aplicada no golpe inimigo seguinte."""
    recuperada = min(int(heroi.mana_maxima * MANA_DEFENDER), heroi.mana_maxima - heroi.mana)
    heroi.mana += recuperada
    return recuperada


def acoes_do_inimigo(inimigo):
    return getattr(inimigo, "acoes", None) or [ACAO_PADRAO]


def escolher_acao_inimigo(inimigo, rng=random):
    """Sorteia a próxima ação do inimigo pelos pesos."""
    acoes = acoes_do_inimigo(inimigo)
    sorteio = rng.random() * sum(acao["peso"] for acao in acoes)
    for acao in acoes:
        sorteio -= acao["peso"]
        if sorteio < 0:
            return acao
    return acoes[-1]


def executar_acao_inimigo(inimigo, heroi, acao, reducao=0.0, rng=random):
    """Aplica a ação sorteada no herói. Devolve (dano_causado, critico)."""
    valor = inimigo.calcular_ataque() * acao.get("multiplicador", 1.0)
    return golpear(
        inimigo,
        heroi,
        valor,
        ignorar_defesa=acao.get("ignorar_defesa", False),
        reducao=reducao,
        rng=rng,
    )


def _txt_critico(critico):
    return " CRÍTICO!" if critico else ""


def iniciar_combate(heroi, inimigo, batalha_tutorial=False, emboscada=False):
    ui.limpar()

    nome_inimigo_display = inimigo.nome_exibido()

    if emboscada:
        ui.narrar(f"Você salta das sombras e embosca o(a) {nome_inimigo_display}!")
        dano_causado, critico = golpear(heroi, inimigo)
        arma_nome = _nome_equipado(heroi.arma_equipada, "mãos livres")
        ui.narrar(
            f"Seu ataque surpresa com a {arma_nome} causa {dano_causado} de dano imediato!"
            + _txt_critico(critico)
        )
        time.sleep(1)
    else:
        ui.narrar(
            f"Um(a) {nome_inimigo_display} surge das sombras e bloqueia o seu caminho!"
        )

    turno = 1
    intencao = escolher_acao_inimigo(inimigo)

    while heroi.esta_vivo() and inimigo.esta_vivo():
        nome_inimigo_display = inimigo.nome_exibido()

        ui.mostrar()
        ui.cabecalho(f"TURNO {turno}")
        ui.mostrar(
            f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP | {heroi.mana}/{heroi.mana_maxima} MP"
        )
        if inimigo.analisado:
            ui.mostrar(f" {inimigo.nome}: {inimigo.vida}/{inimigo.vida_maxima} HP")
        else:
            ui.mostrar(f" {nome_inimigo_display}: ???/??? HP")
        ui.separador()
        ui.mostrar(f" > {intencao['intencao']}")

        escolha = ui.escolher(
            None,
            ACOES_COMBATE,
            prompt="Escolha sua ação (1-7): ",
            msg_invalida="Ação inválida. A tensão atrapalha sua mente.",
        )
        ui.limpar()

        turno_gasto = False
        defendendo = False

        if escolha == "1":
            dano_causado, critico = golpear(heroi, inimigo)
            arma_nome = _nome_equipado(heroi.arma_equipada, "mãos livres")
            ui.narrar(
                f"Você ataca o(a) {nome_inimigo_display} com sua {arma_nome} e causa {dano_causado} de dano!"
                + _txt_critico(critico)
            )
            turno_gasto = True

        elif escolha == "2":
            if not heroi.habilidades:
                ui.mostrar("Você ainda não aprendeu nenhuma habilidade.")
                ui.pausar(VOLTAR_BATALHA)
                continue

            opcoes = {
                str(i + 1): f"{HABILIDADES[hab_id]['nome']} ({HABILIDADES[hab_id]['custo_mp']} MP)"
                for i, hab_id in enumerate(heroi.habilidades)
            }
            opcoes["0"] = "Voltar"
            hab_escolha = ui.escolher(
                "SUAS HABILIDADES", opcoes, prompt="Escolha a habilidade: "
            )
            ui.limpar()

            if hab_escolha == "0":
                ui.mostrar("Ação cancelada.")
                continue

            detalhes = HABILIDADES[heroi.habilidades[int(hab_escolha) - 1]]
            nome_hab = detalhes["nome"]

            if heroi.mana < detalhes["custo_mp"]:
                ui.mostrar(
                    f"MP insuficiente! {nome_hab} requer {detalhes['custo_mp']} MP."
                )
                continue

            heroi.mana -= detalhes["custo_mp"]
            turno_gasto = True

            if detalhes["tipo"] == "fisico":
                valor = heroi.calcular_ataque() * detalhes["multiplicador_dano"]
                dano_causado, critico = golpear(heroi, inimigo, valor)
                ui.narrar(
                    f"Você usa {nome_hab}! O impacto brutal causa {dano_causado} de dano!"
                    + _txt_critico(critico)
                )

            elif detalhes["tipo"] == "magico":
                # Magia ignora a defesa do inimigo
                dano_causado, critico = golpear(
                    heroi, inimigo, detalhes["dano_fixo"], ignorar_defesa=True
                )
                ui.narrar(
                    f"Você conjura {nome_hab}! O ataque mágico atinge em cheio causando {dano_causado} de dano direto!"
                    + _txt_critico(critico)
                )

            elif detalhes["tipo"] == "cura":
                vida_recuperada = heroi.curar(detalhes["cura"])
                ui.narrar(
                    f"Você foca sua energia e usa {nome_hab}! Recuperou {vida_recuperada} HP!"
                )

        elif escolha == "3":
            defendendo = True
            mana = defender(heroi)
            texto = "Você firma os pés e ergue a guarda, à espera do próximo golpe."
            if mana:
                texto += f" Respira fundo e recupera {mana} MP."
            ui.narrar(texto)
            turno_gasto = True

        elif escolha == "5":
            if batalha_tutorial:
                ui.narrar(
                    "Você tenta correr, mas as paredes estreitas e a escuridão bloqueiam sua fuga!"
                )
                ui.narrar("Esta é uma luta pela sobrevivência. Fugir não é uma opção!")
                turno_gasto = True
            else:
                ui.narrar(
                    "Você dá as costas para o perigo e tenta correr desesperadamente..."
                )
                time.sleep(1)

                if random.randint(1, 100) <= 50:
                    ui.narrar(
                        "Você consegue despistar a criatura e escapar com vida... desta vez!"
                    )
                    time.sleep(2)
                    return "fuga"
                ui.narrar(
                    f"O(A) {nome_inimigo_display} é mais rápido e bloqueia sua rota de fuga!"
                )
                turno_gasto = True

        elif escolha == "4":
            lista = heroi.listar_inventario()
            if not lista:
                ui.mostrar("Seu inventário está vazio.")
                ui.pausar(VOLTAR_BATALHA)
                continue

            opcoes = {str(i + 1): rotulo for i, (_, rotulo) in enumerate(lista)}
            opcoes["0"] = "Cancelar"
            escolha_item = ui.escolher(
                "INVENTÁRIO", opcoes, prompt="Escolha o número do item: "
            )

            if escolha_item == "0":
                ui.mostrar("Ação cancelada.")
                continue

            item_id = lista[int(escolha_item) - 1][0]
            if not heroi.pode_usar_item(item_id):
                ui.narrar(heroi.usar_item(item_id))
                ui.pausar(VOLTAR_BATALHA)
                continue
            ui.narrar(heroi.usar_item(item_id))
            turno_gasto = True

        elif escolha == "6":
            mostrar_status(heroi)
            ui.pausar(VOLTAR_BATALHA)
            continue

        else:
            inimigo.analisado = True
            ui.mostrar("\n--- ANALISANDO O INIMIGO ---")
            ui.mostrar("Sua visão se ajusta à escuridão e você reconhece a ameaça.")
            ui.mostrar(f"É um(a) {inimigo.nome} (Level {inimigo.level})!")
            ui.mostrar(f"HP Atual: {inimigo.vida}/{inimigo.vida_maxima}")
            ui.mostrar(
                f"Força de Ataque: {inimigo.ataque_base} | Defesa: {inimigo.defesa_base}"
            )
            ui.pausar(VOLTAR_BATALHA)
            continue

        if inimigo.esta_vivo() and turno_gasto:
            time.sleep(1)
            dano_sofrido, critico = executar_acao_inimigo(
                inimigo, heroi, intencao, reducao=REDUCAO_DEFENDER if defendendo else 0.0
            )
            texto = f"\nO(A) {nome_inimigo_display} {intencao['golpe']}"
            if defendendo:
                texto += f", mas sua guarda absorve parte do impacto: {dano_sofrido} de dano."
            else:
                texto += f", causando {dano_sofrido} de dano!"
            ui.narrar(texto + _txt_critico(critico))
            time.sleep(1)
            intencao = escolher_acao_inimigo(inimigo)

        if turno_gasto:
            turno += 1

    if heroi.esta_vivo():
        ui.narrar("\n" + inimigo.msg_derrota)
        time.sleep(3)
        return "vitoria"

    ui.narrar(
        "\nSua visão escurece... O frio do chão é a última coisa que você sente antes do fim."
    )
    time.sleep(3)
    return "derrota"


def mostrar_status(heroi):
    ui.mostrar("\n--- SEU STATUS ---")
    ui.mostrar(
        f"Nome: {heroi.nome} | Level: {heroi.level} ({heroi.xp}/{heroi.xp_necessario} XP)"
    )
    ui.mostrar(f"Pontos de Habilidade: {heroi.pontos_habilidade}")
    ui.mostrar(f"HP: {heroi.vida}/{heroi.vida_maxima}")
    ui.mostrar(
        f"Ataque Total: {heroi.calcular_ataque()} | Defesa: {heroi.calcular_defesa()}"
    )
    ui.mostrar(f"Arma Equipada: {_nome_equipado(heroi.arma_equipada, 'Nenhuma')}")
    ui.mostrar(f"Armadura Equipada: {_nome_equipado(heroi.armadura_equipada, 'Nenhuma')}")
    ui.mostrar(f"Dinheiro: {moedas.formatar(heroi.dinheiro)}")


def _nome_equipado(item_id, padrao):
    return itens.nome(item_id) if item_id else padrao
