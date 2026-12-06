import os

from core import utils


def limpar_tela():
    # Limpa o terminal do VSCode/Windows (cls) ou Linux/Mac (clear)
    os.system("cls" if os.name == "nt" else "clear")


def exibir_titulo():
    print("========================================")
    print("             O DESPERTAR                ")  # Podemos mudar o título depois
    print("========================================")
    print("1. Novo Jogo")
    print("2. Carregar Jogo")
    print("3. Opções")
    print("4. Sair")
    print("========================================")


def menu_principal():
    while True:
        limpar_tela()
        exibir_titulo()

        escolha = input("\nO que você deseja fazer? (1-4): ")

        if escolha == "1":
            return "novo_jogo"
        elif escolha == "2":
            return "carregar_jogo"
        elif escolha == "3":
            menu_opcoes()
        elif escolha == "4":
            return "sair"
        else:
            input("\nOpção inválida. Pressione ENTER para tentar novamente.")


def menu_opcoes():
    while True:
        limpar_tela()
        atual = next(
            (
                nome
                for nome, valor in utils.OPCOES_VELOCIDADE.values()
                if valor == utils.VELOCIDADE_TEXTO
            ),
            "Personalizada",
        )
        print("========================================")
        print("                OPÇÕES                  ")
        print("========================================")
        print(f"Velocidade do texto: {atual}")
        print("----------------------------------------")
        for chave, (nome, _) in utils.OPCOES_VELOCIDADE.items():
            print(f"{chave}. {nome}")
        print("0. Voltar")
        print("========================================")

        escolha = input("\nEscolha a velocidade do texto: ")

        if escolha == "0":
            return
        if escolha in utils.OPCOES_VELOCIDADE:
            utils.definir_velocidade_texto(utils.OPCOES_VELOCIDADE[escolha][1])
            utils.escrever_texto("Assim o texto vai aparecer durante o jogo.")
            input("\n(Pressione ENTER para continuar)")
        else:
            input("\nOpção inválida. Pressione ENTER para tentar novamente.")
