import time
import random
from core import ui
from core.habilidades import CATALOGO_HABILIDADES

ACOES_COMBATE = {
    "1": "Atacar",
    "2": "Habilidade / Magia",
    "3": "Fugir",
    "4": "Usar Item",
    "5": "Verificar Status (Ação Livre)",
    "6": "Analisar Inimigo (Ação Livre)",
}

VOLTAR_BATALHA = "(Pressione ENTER para voltar à batalha)"


def iniciar_combate(heroi, inimigo, batalha_tutorial=False, emboscada=False):
    ui.limpar()

    nome_inimigo_display = inimigo.nome_exibido()

    if emboscada:
        ui.narrar(f"Você salta das sombras e embosca o(a) {nome_inimigo_display}!")
        dano_emboscada = heroi.calcular_ataque()
        dano_causado = inimigo.receber_dano(dano_emboscada)
        arma_nome = (
            heroi.arma_equipada["nome"] if heroi.arma_equipada else "mãos livres"
        )
        ui.narrar(
            f"Seu ataque surpresa com a {arma_nome} causa {dano_causado} de dano imediato!"
        )
        time.sleep(1)
    else:
        ui.narrar(
            f"Um(a) {nome_inimigo_display} surge das sombras e bloqueia o seu caminho!"
        )

    turno = 1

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

        escolha = ui.escolher(
            None,
            ACOES_COMBATE,
            prompt="Escolha sua ação (1-6): ",
            msg_invalida="Ação inválida. A tensão atrapalha sua mente.",
        )
        ui.limpar()

        turno_gasto = False

        if escolha == "1":
            dano_heroi = heroi.calcular_ataque()
            dano_causado = inimigo.receber_dano(dano_heroi)
            arma_nome = (
                heroi.arma_equipada["nome"] if heroi.arma_equipada else "mãos livres"
            )
            ui.narrar(
                f"Você ataca o(a) {nome_inimigo_display} com sua {arma_nome} e causa {dano_causado} de dano!"
            )
            turno_gasto = True

        elif escolha == "2":
            if not heroi.habilidades:
                ui.mostrar("Você ainda não aprendeu nenhuma habilidade.")
                ui.pausar(VOLTAR_BATALHA)
                continue

            opcoes = {
                str(i + 1): f"{hab_nome} ({CATALOGO_HABILIDADES[hab_nome]['custo_mp']} MP)"
                for i, hab_nome in enumerate(heroi.habilidades)
            }
            opcoes["0"] = "Voltar"
            hab_escolha = ui.escolher(
                "SUAS HABILIDADES", opcoes, prompt="Escolha a habilidade: "
            )
            ui.limpar()

            if hab_escolha == "0":
                ui.mostrar("Ação cancelada.")
                continue

            nome_hab = heroi.habilidades[int(hab_escolha) - 1]
            detalhes = CATALOGO_HABILIDADES[nome_hab]

            if heroi.mana < detalhes["custo_mp"]:
                ui.mostrar(
                    f"MP insuficiente! {nome_hab} requer {detalhes['custo_mp']} MP."
                )
                continue

            heroi.mana -= detalhes["custo_mp"]
            turno_gasto = True

            if detalhes["tipo"] == "fisico":
                dano_base = heroi.calcular_ataque()
                dano_skill = int(dano_base * detalhes["multiplicador_dano"])
                dano_causado = inimigo.receber_dano(dano_skill)
                ui.narrar(
                    f"Você usa {nome_hab}! O impacto brutal causa {dano_causado} de dano!"
                )

            elif detalhes["tipo"] == "magico":
                # Magia ignora a defesa do inimigo
                dano_causado = inimigo.receber_dano(
                    detalhes["dano_fixo"], ignorar_defesa=True
                )
                ui.narrar(
                    f"Você conjura {nome_hab}! O ataque mágico atinge em cheio causando {dano_causado} de dano direto!"
                )

            elif detalhes["tipo"] == "cura":
                vida_recuperada = heroi.curar(detalhes["cura"])
                ui.narrar(
                    f"Você foca sua energia e usa {nome_hab}! Recuperou {vida_recuperada} HP!"
                )

        elif escolha == "3":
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
            if not heroi.mostrar_inventario():
                ui.pausar(VOLTAR_BATALHA)
                continue

            escolha_item = ui.ler("\nEscolha o número do item (ou '0' para cancelar): ")

            if escolha_item.isdigit() and int(escolha_item) > 0:
                indice_item = int(escolha_item) - 1
                if heroi.pode_usar_item(indice_item):
                    ui.narrar(heroi.usar_item(indice_item))
                    turno_gasto = True
                elif 0 <= indice_item < len(heroi.inventario):
                    ui.narrar(heroi.usar_item(indice_item))
                    ui.pausar(VOLTAR_BATALHA)
                    continue
                else:
                    ui.mostrar("Opção de item inválida.")
                    continue
            else:
                ui.mostrar("Ação cancelada.")
                continue

        elif escolha == "5":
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
            dano_sofrido = heroi.receber_dano(inimigo.ataque_base)
            ui.narrar(
                f"\nO(A) {nome_inimigo_display} avança e te atinge, causando {dano_sofrido} de dano!"
            )
            time.sleep(1)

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
    arma_nome = heroi.arma_equipada["nome"] if heroi.arma_equipada else "Nenhuma"
    armadura_nome = (
        heroi.armadura_equipada["nome"] if heroi.armadura_equipada else "Nenhuma"
    )
    ui.mostrar(f"Arma Equipada: {arma_nome}")
    ui.mostrar(f"Armadura Equipada: {armadura_nome}")
    d = heroi.dinheiro
    ui.mostrar(
        f"Dinheiro: {d['cobre']} PC | {d['prata']} PP | {d['ouro']} PO | {d['platina']} PL"
    )
    ui.mostrar(f"Total estimado: {heroi.total_em_ouro():.2f} PO")
