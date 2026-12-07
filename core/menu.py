from core import ui, utils

# Mantido para os módulos que ainda importam daqui.
limpar_tela = ui.limpar

OPCOES_TITULO = {
    "1": "Novo Jogo",
    "2": "Carregar Jogo",
    "3": "Opções",
    "4": "Sair",
}


def menu_principal():
    while True:
        ui.limpar()
        escolha = ui.escolher(
            "O DESPERTAR", OPCOES_TITULO, prompt="O que você deseja fazer? (1-4): "
        )

        if escolha == "1":
            return "novo_jogo"
        elif escolha == "2":
            return "carregar_jogo"
        elif escolha == "3":
            menu_opcoes()
        else:
            return "sair"


def menu_opcoes():
    while True:
        ui.limpar()
        atual = next(
            (
                nome
                for nome, valor in utils.OPCOES_VELOCIDADE.values()
                if valor == utils.VELOCIDADE_TEXTO
            ),
            "Personalizada",
        )
        ui.cabecalho("OPÇÕES")
        ui.mostrar(f"Velocidade do texto: {atual}")
        ui.mostrar("-" * ui.LARGURA)
        opcoes = {chave: nome for chave, (nome, _) in utils.OPCOES_VELOCIDADE.items()}
        opcoes["0"] = "Voltar"
        escolha = ui.escolher(None, opcoes, prompt="Escolha a velocidade do texto: ")

        if escolha == "0":
            return
        utils.definir_velocidade_texto(utils.OPCOES_VELOCIDADE[escolha][1])
        ui.narrar("Assim o texto vai aparecer durante o jogo.")
        ui.pausar()
