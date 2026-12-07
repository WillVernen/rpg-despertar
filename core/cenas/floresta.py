import time
import random

from core.utils import escrever_texto
from core.menu import limpar_tela
from core.loja import mercador_floresta
from core.dados.inimigos import criar_inimigo
from core.combate import iniciar_combate
from core.cenas.comum import menu_personagem_livre


def cena_superficie(heroi):
    limpar_tela()
    print("\n" + "=" * 45)
    print("                 A SUPERFÍCIE                  ")
    print("=" * 45)
    escrever_texto("O ar frio da noite atinge o seu rosto. Você respira fundo.")
    escrever_texto("O cheiro de lodo e masmorra fica para trás. Você vê uma densa floresta de pinheiros sob o luar.")
    time.sleep(1)

    escrever_texto("\nVocê olha para cima e, cortando o céu escuro ao longe, uma luz circular gira lentamente.")
    escrever_texto("O Farol.")
    time.sleep(3)

    escrever_texto(f"\nParabéns, {heroi.nome}! Você sobreviveu à masmorra inicial.")
    escrever_texto("Mas a verdadeira jornada por respostas acabou de começar...")
    print("\n" + "=" * 45)
    input("\n[ FIM DO PRÓLOGO - Pressione ENTER para continuar ]")

    return "floresta_inicio"


def cena_acampamento(heroi):
    while True:
        limpar_tela()
        print("\n" + "=" * 45)
        print("              FOGO DE ACAMPAMENTO              ")
        print("=" * 45)
        print(f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP")
        print("=" * 45)
        print("As chamas estalam suavemente, oferecendo um breve alívio contra o frio.")
        print("A luz afasta as sombras da floresta. Este é um local seguro.")
        print("=" * 45)

        print("1. Descansar junto ao fogo (Recupera todo o HP/MP)")
        print("2. Menu do Personagem (Salvar Jogo)")
        print("3. Retornar à trilha principal")
        print("=" * 45)

        escolha = input("\nO que você faz?: ")

        if escolha == "1":
            limpar_tela()
            if heroi.vida == heroi.vida_maxima and heroi.mana == heroi.mana_maxima:
                escrever_texto("Você já está totalmente descansado. Suas feridas estão curadas.")
            else:
                escrever_texto("Você se deita perto das chamas, fecha os olhos e dorme um sono sem sonhos...")
                time.sleep(3)
                heroi.vida = heroi.vida_maxima
                heroi.mana = heroi.mana_maxima
                escrever_texto("\nVocê acordou revigorado! Seu HP e MP foram totalmente restaurados.")
            input("\n(Pressione ENTER para continuar)")

        elif escolha == "2":
            menu_personagem_livre(heroi, "acampamento")

        elif escolha == "3":
            limpar_tela()
            escrever_texto("Você apaga as brasas com um pouco de terra e volta para a escuridão da floresta.")
            time.sleep(3)
            return "floresta_inicio"

        else:
            print("\nOpção inválida.")
            time.sleep(2)


def cena_floresta_inicio(heroi):
    while True:
        limpar_tela()
        print("\n" + "=" * 45)
        print("               A FLORESTA OBSCURA              ")
        print("=" * 45)
        print("O vento assobia entre os pinheiros altos. O Farol ilumina o céu distante.")
        print("A trilha se divide. De um lado, você vê a fumaça de um acampamento.")
        print("Do outro, a figura encurvada de um mercador te observa.")
        print("=" * 45)

        print("1. Aproximar-se do Mercador Errante")
        print("2. Ir para o Fogo de Acampamento (Descansar e Salvar)")
        print("3. Seguir a trilha em direção ao Farol (Avançar na história)")
        print("4. Menu do Personagem")
        print("=" * 45)

        escolha = input("\nO que você faz?: ")

        if escolha == "1":
            mercador_floresta(heroi)

        elif escolha == "2":
            limpar_tela()
            escrever_texto("Você caminha em direção à fumaça e encontra uma pequena clareira...")
            time.sleep(1)
            return "acampamento"  # Envia o jogador para a nova cena

        elif escolha == "3":
            limpar_tela()
            escrever_texto("Você se afasta do acampamento e entra na escuridão da trilha principal...")
            time.sleep(1)
            return "trilha_lobos"

        elif escolha == "4":
            menu_personagem_livre(heroi, "floresta_inicio")

        else:
            print("\nOpção inválida.")
            time.sleep(1)


def cena_trilha_lobos(heroi):
    # Inicializa o progresso para saber se o obstáculo já foi superado
    if "lobo_derrotado" not in heroi.progresso:
        heroi.progresso["lobo_derrotado"] = False

    narrado = None  # estado do lobo cuja descrição já foi digitada
    while True:
        limpar_tela()
        print("\n" + "=" * 45)
        print("          TRILHA PARA O FAROL - A PATRULHA         ")
        print("=" * 45)

        estado = heroi.progresso["lobo_derrotado"]
        narrar = print if narrado == estado else escrever_texto
        narrado = estado

        # Se o lobo já foi derrotado (ou despistado)
        if estado:
            narrar("O caminho de terra escura está silencioso.")
            narrar("A silhueta do Farol parece um pouco mais próxima agora.")
            print("=" * 45)
            print("1. Continuar a jornada em direção ao Farol")
            print("2. Voltar para o Acampamento")
            print("3. Menu do Personagem")
            print("=" * 45)

            escolha = input("\nO que você faz?: ")

            if escolha == "1":
                limpar_tela()
                escrever_texto("Você segue pela trilha, adentrando ainda mais os mistérios da floresta...")
                input("\n[Fim da Atualização 1.1 - Pressione ENTER para voltar]")
                return "fim_de_jogo"
            elif escolha == "2":
                return "floresta_inicio"
            elif escolha == "3":
                menu_personagem_livre(heroi, "trilha_lobos")
            else:
                print("\nOpção inválida.")
                time.sleep(1)

        # Se for a primeira vez encontrando o lobo
        else:
            narrar("Você avança sorrateiramente pela trilha. Um rosnado gutural corta o silêncio.")
            narrar("À frente, dois olhos vermelhos brilham na escuridão.")
            narrar("É um [Lobo Corrompido] patrulhando a área. Ele ainda não notou sua presença.")
            print("=" * 45)
            print("1. Tentar passar furtivamente pelas sombras (50% de chance de sucesso)")
            print("2. Armar uma emboscada e atacar primeiro (Garante um ataque extra)")
            print("3. Recuar furtivamente para o Acampamento")
            print("4. Menu do Personagem")
            print("=" * 45)

            escolha = input("\nO que você faz?: ")

            if escolha == "1":
                limpar_tela()
                escrever_texto("Você prende a respiração e pisa suavemente entre as folhas secas...")
                time.sleep(2)

                # RNG: Sorteia um número de 1 a 100. Se for <= 50, é sucesso.
                chance = random.randint(1, 100)

                if chance <= 50:
                    escrever_texto("\nSUCESSO! Você desliza pelas sombras como um fantasma.")
                    escrever_texto("A fera não percebe nada, e você deixa o perigo para trás.")
                    heroi.progresso["lobo_derrotado"] = True
                    input("\n(Pressione ENTER para continuar)")
                else:
                    escrever_texto("\n*CRACK*... Você pisa em um galho seco!")
                    escrever_texto("O Lobo Corrompido se vira e avança violentamente na sua direção!")
                    input("\n(Pressione ENTER para se defender!)")

                    lobo = criar_inimigo("lobo_corrompido")
                    resultado = iniciar_combate(
                        heroi, lobo
                    )  # Combate normal, você perdeu a surpresa

                    if resultado == "vitoria":
                        resolver_vitoria_lobo(heroi, lobo)
                    elif resultado == "fuga":
                        limpar_tela()
                        escrever_texto("Você corre de volta para a segurança do Acampamento com o coração acelerado.")
                        time.sleep(2)
                        return "floresta_inicio"  # Retorna o jogador para a área segura
                    else:
                        return "derrota"

            elif escolha == "2":
                limpar_tela()
                escrever_texto("Você saca sua arma e aguarda o momento perfeito no matagal...")
                input("\n(Pressione ENTER para saltar sobre a fera!)")

                lobo = criar_inimigo("lobo_corrompido")
                # Chama o combate passando emboscada=True
                resultado = iniciar_combate(heroi, lobo, emboscada=True)

                if resultado == "vitoria":
                    resolver_vitoria_lobo(heroi, lobo)
                elif resultado == "fuga":
                    limpar_tela()
                    escrever_texto("Você abandona a luta e recua correndo para a beirada da floresta.")
                    time.sleep(2)
                    return "floresta_inicio"  # Retorna o jogador para a área segura
                else:
                    return "derrota"

            elif escolha == "3":
                return "floresta_inicio"

            elif escolha == "4":
                menu_personagem_livre(heroi, "trilha_lobos")
            else:
                print("\nOpção inválida.")
                time.sleep(1)


def resolver_vitoria_lobo(heroi, inimigo_derrotado):
    """Função auxiliar para entregar o loot se o jogador vencer o lobo."""
    limpar_tela()
    escrever_texto("A fera demoníaca cai inerte no chão, dissipando uma fumaça negra.")
    time.sleep(1)
    escrever_texto("\nVasculhando os restos mortais, você encontra [1 Dente de Lobo] e [10 Peças de Cobre].")

    heroi.adicionar_item("dente_lobo")
    heroi.adicionar_dinheiro(10)
    heroi.progresso["lobo_derrotado"] = True

    # Entrega o XP do lobo
    mensagens_xp = heroi.ganhar_xp(inimigo_derrotado.xp_recompensa)
    for msg in mensagens_xp:
        print(f"{msg}")

    input("\n(Pressione ENTER para continuar a exploração...)")
