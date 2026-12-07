import time
from core.utils import escrever_texto
from core.menu import limpar_tela
from core.dados import moedas
from core.dados.itens import ITENS

POCAO = ITENS["pocao_cura"]
BROQUEL = ITENS["broquel_madeira"]
ANEL = ITENS["anel_emblema_apagado"]


def mercador_floresta(heroi):
    limpar_tela()
    escrever_texto(
        "Uma figura encurvada, coberta por um manto de retalhos, está sentada sobre um tronco."
    )
    escrever_texto(
        "Seu rosto está oculto nas sombras do capuz. Ele expõe algumas mercadorias em um pano velho."
    )
    escrever_texto(
        "- 'Ora, ora... um sobrevivente das profundezas. O que deseja comprar?'"
    )
    time.sleep(5)

    while True:
        limpar_tela()
        print("\n" + "=" * 45)
        print("           MERCADOR ERRANTE (O COLECIONADOR)       ")
        print("=" * 45)
        print(f" Seu dinheiro: {moedas.formatar(heroi.dinheiro)}")
        print("=" * 45)
        print(
            f"1. Comprar [{POCAO['nome']}] (Recupera {POCAO['valor']} HP) - Custo: {moedas.formatar(POCAO['preco'])}"
        )
        print(
            f"2. Comprar [{BROQUEL['nome']}] (Defesa +{BROQUEL['bonus']}) - Custo: {moedas.formatar(BROQUEL['preco'])}"
        )

        # O mercador faz uma oferta tentadora pelo anel se o jogador o tiver
        tem_anel = heroi.tem_item("anel_emblema_apagado")
        if tem_anel:
            print(
                f"3. Vender [{ANEL['nome']}] - Ele oferece: {moedas.formatar(ANEL['preco_venda'])}!"
            )

        print("4. Sair da Loja")
        print("=" * 45)

        escolha = input("\nFaça sua escolha: ")

        if escolha == "1":
            if heroi.gastar_dinheiro(POCAO["preco"]):
                heroi.adicionar_item("pocao_cura")
                print(f"\nVocê comprou uma {POCAO['nome']}!")
            else:
                print("\n- 'Sem moedas suficientes, viajante. Não faço caridade.'")
            input("\n(Pressione ENTER para continuar)")

        elif escolha == "2":
            # Verifica se já não comprou antes para não gastar à toa
            if heroi.armadura_equipada == "broquel_madeira":
                print("\n- 'Você já comprou o meu único escudo, guerreiro.'")
            elif heroi.gastar_dinheiro(BROQUEL["preco"]):
                heroi.equipar_armadura("broquel_madeira")
                print(
                    f"\nVocê equipou o {BROQUEL['nome']}. Sua Defesa subiu para {heroi.calcular_defesa()}!"
                )
            else:
                print("\n- 'Faltam moedas. Volte quando tiver fundos.'")
            input("\n(Pressione ENTER para continuar)")

        elif escolha == "3" and tem_anel:
            limpar_tela()
            escrever_texto(
                "O mercador estica uma mão ossuda e trêmula em direção ao anel."
            )
            escrever_texto(
                "- 'Essa relíquia... não pertence a você. Deixe comigo e seja rico.'"
            )

            confirma = input("\nTem certeza que deseja vender o Anel? (s/n): ").lower()
            if confirma == "s":
                heroi.remover_item("anel_emblema_apagado")
                heroi.adicionar_dinheiro(ANEL["preco_venda"])
                print(
                    f"\nVocê vendeu o Anel e recebeu {moedas.formatar(ANEL['preco_venda'])}!"
                )
                escrever_texto("- 'Uma escolha... sábia. Hehehe...'")
            else:
                print("\nVocê recua com o anel. O mercador resmunga em frustração.")
            input("\n(Pressione ENTER para continuar)")

        elif escolha == "4":
            escrever_texto("\n- 'Até a próxima... se houver uma próxima.'")
            time.sleep(3)
            break
        else:
            print("\nOpção inválida.")
            time.sleep(2)
